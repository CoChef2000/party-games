/* Raum-Server: leitet nur Nachrichten weiter und kennt keine Spiele. Soll nie geaendert werden muessen.

   Verbinden:  wss://<adresse>/r/CODE?t=TOKEN            beitreten (oder wiederverbinden)
               wss://<adresse>/r/CODE?t=TOKEN&host=MAX   Raum erstellen, MAX = Plaetze inklusive Host (2..8)
   Platz 0 ist der Host.

   Server -> Geraet:  "!{...}"            Ereignis: hello, join, leave, err
   Host   -> Server:  "text"              an alle Mitspieler
                      "@2 text"           nur an Platz 2
                      "!kick 2"           Platz 2 freigeben
                      "!close"            Raum schliessen
   Gast   -> Server:  "text"              kommt beim Host als "@2 text" an
   "ping" wird immer mit "pong" beantwortet.                                      */
import { DurableObject } from 'cloudflare:workers';

const MAX_LEN = 65536;
const IDLE_MS = 6 * 3600 * 1000;

export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    const m = u.pathname.match(/^\/r\/([A-Z0-9]{4,8})$/);
    if (!m) return new Response('Party-Games Raum-Server laeuft', { status: u.pathname === '/' ? 200 : 404 });
    if (req.headers.get('Upgrade') !== 'websocket') return new Response('WebSocket erwartet', { status: 426 });
    return env.ROOM.get(env.ROOM.idFromName(m[1])).fetch(req);
  },
};

export class Room extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
  }

  async fetch(req) {
    const u = new URL(req.url);
    const t = (u.searchParams.get('t') || '').slice(0, 64);
    const host = u.searchParams.get('host');
    const [client, ws] = Object.values(new WebSocketPair());
    const refuse = why => {
      ws.accept();
      ws.send('!' + JSON.stringify({ e: 'err', why }));
      ws.close(4000, why);
      return new Response(null, { status: 101, webSocket: client });
    };
    if (t.length < 8) return refuse('token');

    let room = await this.ctx.storage.get('room');
    if (!room) {
      if (host === null) return refuse('unknown');
      const max = Math.min(8, Math.max(2, parseInt(host, 10) || 4));
      room = { max, seats: { [t]: 0 } };
    }
    let slot = room.seats[t];
    if (slot === undefined) {
      if (host !== null) return refuse('taken');
      const used = new Set(Object.values(room.seats));
      for (slot = 1; slot < room.max && used.has(slot); slot++);
      if (slot >= room.max) return refuse('full');
      room.seats[t] = slot;
    }
    await this.ctx.storage.put('room', room);
    await this.ctx.storage.setAlarm(Date.now() + IDLE_MS);

    // Alte Verbindung desselben Platzes ersetzen (z. B. nach Funkloch)
    for (const old of this.ctx.getWebSockets('s' + slot)) {
      old.serializeAttachment({ slot, gone: true });
      old.close(4001, 'replaced');
    }
    this.ctx.acceptWebSocket(ws, ['s' + slot]);
    ws.serializeAttachment({ slot });
    const online = [...new Set(this.live().map(([, s]) => s))].sort();
    this.send(ws, '!' + JSON.stringify({ e: 'hello', you: slot, max: room.max, online }));
    for (const [o, s] of this.live()) if (s !== slot) this.send(o, '!' + JSON.stringify({ e: 'join', p: slot }));
    return new Response(null, { status: 101, webSocket: client });
  }

  live() {
    return this.ctx.getWebSockets()
      .map(w => [w, w.deserializeAttachment()])
      .filter(([w, a]) => a && !a.gone && w.readyState === 1)
      .map(([w, a]) => [w, a.slot]);
  }

  send(ws, msg) { try { ws.send(msg); } catch (e) { /* Verbindung gerade weg */ } }

  async webSocketMessage(ws, msg) {
    const a = ws.deserializeAttachment();
    if (!a || a.gone || typeof msg !== 'string' || msg.length > MAX_LEN) return;
    if (a.slot !== 0) {
      for (const [o, s] of this.live()) if (s === 0) this.send(o, '@' + a.slot + ' ' + msg);
      return;
    }
    if (msg === '!close') return this.destroy();
    if (msg.startsWith('!kick ')) return this.kick(parseInt(msg.slice(6), 10));
    let to = null;
    const m = msg.match(/^@(\d) /);
    if (m) { to = +m[1]; msg = msg.slice(3); }
    for (const [o, s] of this.live()) if (s !== 0 && (to === null || s === to)) this.send(o, msg);
  }

  async kick(slot) {
    const room = await this.ctx.storage.get('room');
    if (!room || !(slot > 0)) return;
    for (const t in room.seats) if (room.seats[t] === slot) delete room.seats[t];
    await this.ctx.storage.put('room', room);
    for (const [o, s] of this.live()) if (s === slot) this.drop(o, s, 'kicked');
    for (const [o, s] of this.live()) if (s === 0) this.send(o, '!' + JSON.stringify({ e: 'leave', p: slot }));
  }

  drop(ws, slot, why) {
    ws.serializeAttachment({ slot, gone: true });
    this.send(ws, '!' + JSON.stringify({ e: 'err', why }));
    try { ws.close(4000, why); } catch (e) { /* schon zu */ }
  }

  async destroy() {
    for (const [o, s] of this.live()) this.drop(o, s, 'closed');
    await this.ctx.storage.deleteAlarm();
    await this.ctx.storage.deleteAll();
  }

  // Verbindung verloren: Platz bleibt reserviert, die anderen erfahren es
  gone(ws) {
    const a = ws.deserializeAttachment();
    if (!a || a.gone) return;
    ws.serializeAttachment({ slot: a.slot, gone: true });
    for (const [o] of this.live()) this.send(o, '!' + JSON.stringify({ e: 'leave', p: a.slot }));
  }
  async webSocketClose(ws) { this.gone(ws); try { ws.close(1000); } catch (e) { /* schon zu */ } }
  async webSocketError(ws) { this.gone(ws); }

  // Leere Raeume nach einigen Stunden loeschen
  async alarm() {
    if (this.live().length) await this.ctx.storage.setAlarm(Date.now() + IDLE_MS);
    else await this.destroy();
  }
}
