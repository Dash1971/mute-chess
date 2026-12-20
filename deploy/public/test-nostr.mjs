import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import http from 'node:http';

const root = await mkdtemp(join(tmpdir(), 'mutechess-gateway-'));
let server, upstream;
let websocketUpgrades = 0;
try {
  upstream = http.createServer((req, res) => { res.writeHead(209); res.end(req.url); });
  upstream.on('upgrade', (_req, socket) => {
    websocketUpgrades++;
    socket.end('HTTP/1.1 101 Switching Protocols\r\nConnection: Upgrade\r\nUpgrade: websocket\r\n\r\n');
  });
  await new Promise(resolve => upstream.listen(0, '127.0.0.1', resolve));
  await mkdir(join(root, 'lila/public/nosweat'), { recursive: true });
  await writeFile(join(root, 'RELEASE.json'), JSON.stringify({ gitCommit: 'test-revision' }));
  for (const name of ['app-icon-512.png', 'social.png', 'favicon-32.png']) {
    await writeFile(join(root, 'lila/public/nosweat', name), 'image-fixture');
  }
  const source = await readFile(new URL('./gateway.mjs', import.meta.url), 'utf8');
  // Change only deployment paths and the listen call; execute the real request handler.
  const fixture = source.replaceAll('/opt/nosweatchess/current', root)
    .replace('port: 29663', `port: ${upstream.address().port}`)
    .replace('port: 29664', `port: ${upstream.address().port}`)
    .replace(/^server\.listen\(29660,.*$/m, 'export { server };');
  assert.notEqual(fixture, source);
  await writeFile(join(root, 'gateway.mjs'), fixture);
  await writeFile(join(root, 'public-surface.mjs'), await readFile(new URL('./public-surface.mjs', import.meta.url)));
  ({ server } = await import(join(root, 'gateway.mjs')));
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = `http://127.0.0.1:${server.address().port}`;
  const upgrade = path => new Promise((resolve, reject) => {
    const req = http.request(origin + path, { headers: {
      Host: 'mutechess.org', Origin: 'https://mutechess.org',
      Connection: 'Upgrade', Upgrade: 'websocket', 'Sec-WebSocket-Version': '13',
      'Sec-WebSocket-Key': 'dGhlIHNhbXBsZSBub25jZQ=='
    } });
    req.on('upgrade', (res, socket) => { socket.destroy(); resolve(res.statusCode); });
    req.on('response', res => { res.resume(); resolve(res.statusCode); });
    req.on('error', err => err.code === 'ECONNRESET' ? resolve('closed') : reject(err));
    req.setTimeout(2000, () => req.destroy(new Error('Gateway upgrade test timed out')));
    req.end();
  });
  // Exercise the actual upgrade handler: no Racer room may reach the shared room namespace.
  for (const path of ['/racer/fixture?sri=security381', '/racer/fixture/socket/v5?sri=security381'])
    assert.equal(await upgrade(path), 'closed');
  assert.equal(websocketUpgrades, 0);
  assert.equal(await upgrade('/analysis/socket/v5?sri=security381'), 101);
  assert.equal(websocketUpgrades, 1);
  const request = (path, method = 'GET', host = 'mutechess.org', ip = '127.0.0.1') => new Promise((resolve, reject) => {
    const req = http.request(origin + path, { method, headers: { Host: host, Origin: 'https://primal.net', 'CF-Connecting-IP': ip } }, res => {
      const chunks = [];
      res.on('data', chunk => chunks.push(chunk));
      res.on('end', () => resolve({ status: res.statusCode, headers: new Headers(res.headers),
        json: async () => JSON.parse(Buffer.concat(chunks).toString()),
        arrayBuffer: async () => Buffer.concat(chunks) }));
    });
    req.on('error', reject); req.end();
  });
  // Real handler regression: a catalog browse must neither break images nor exhaust page actions.
  for (let i = 0; i < 650; i++)
    assert.equal((await request('/assets/nosweat/favicon-32.png', 'HEAD', 'mutechess.org', '192.0.2.126')).status, 200);
  assert.equal((await request('/account/profile', 'GET', 'mutechess.org', '192.0.2.126')).status, 209);
  for (let i = 0; i < 599; i++)
    assert.equal((await request('/account/profile', 'GET', 'mutechess.org', '192.0.2.126')).status, 209);
  assert.equal((await request('/account/profile', 'GET', 'mutechess.org', '192.0.2.126')).status, 429);
  const response = await request('/.well-known/nostr.json?name=mutechess');
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /^application\/json/);
  assert.equal(response.headers.get('access-control-allow-origin'), '*');
  assert.equal(response.headers.get('cross-origin-resource-policy'), 'cross-origin');
  const identity = await response.json();
  assert.equal(identity.names.mutechess, '76be7cd760ed47c0414c6b1d769ae12db25e98f60cf045388ad2e5d8b7c31050');
  assert.equal(identity.names._, identity.names.mutechess);
  assert.equal(identity.names.club, identity.names.mutechess);
  assert.equal(identity.relays[identity.names.mutechess].length, 3);
  assert.equal((await request('/.well-known/nostr.json?name=unknown')).status, 200);
  assert.equal((await request('/.well-known/nostr.json', 'HEAD')).status, 200);
  assert.equal((await request('/.well-known/nostr.json', 'OPTIONS')).status, 204);
  assert.equal((await request('/.well-known/nostr.json', 'POST')).status, 405);
  assert.equal((await request('/.well-known/nostr.json', 'GET', 'evil.example')).status, 421);
  assert.equal((await request('/.well-known/other.json')).status, 404);
  assert.equal((await request('/metrics')).status, 404);
  for (const [path, method] of [
    ...['en','de','fr','ru','pt','hi','ja','zh','ko','es'].map(code => ['/' + code, 'GET']),
    ['/translation/select','POST'], ['/player','GET'], ['/player','HEAD'], ['/player/top/blitz?page=2','GET'], ['/player/top/ultraBullet','GET'],
    ['/stat/rating/distribution/blitz','GET'],
    ['/export/fen.gif?fen=test','GET'], ['/embed/analysis?fen=test','GET'], ['/embed/game/abcdefgh/white','HEAD'],
    ['/player/search/QuietProxy','GET'], ['/api/player/autocomplete?term=Alice%20Smith&publicName=1','GET'], ['/club/nostr','GET'],
    ['/challenge','GET'], ['/challenge/abcdefgh','GET'], ['/challenge/abcdefgh/accept','POST'],
    ['/challenge/abcdefgh/decline','POST'], ['/challenge/abcdefgh/cancel','POST'], ['/setup/friend?user=friend','POST'],
    ['/rel/follow/friend','POST'], ['/rel/unfollow/friend','POST'], ['/rel/block/friend','POST'], ['/rel/unblock/friend','POST'], ['/rel/blocks','GET'],
    ['/about','GET'], ['/faq','GET'], ['/contact','GET'], ['/terms-of-service','GET'], ['/privacy','HEAD'], ['/analysis', 'GET'], ['/account/preferences/display','GET'], ['/account/preferences/chess-clock','HEAD'],
    ['/account/preferences/game-behavior','GET'], ['/account/preferences/engine-analysis','GET'], ['/account/preferences/engine-analysis','HEAD'], ['/account/preferences','POST'],
    ['/account/preferences/notification','POST'], ['/storm','GET'], ['/storm','POST'], ['/streak','GET'],
    ['/api/streak','GET'], ['/api/player/autocomplete?term=Native','GET'],  ['/learn','GET'], ['/learn/score','POST'],
    ['/training/coordinate','GET'], ['/training/coordinate/score','POST'], ['/practice','GET'],
    ['/practice/load/BJy6fEDf/01234567','GET'], ['/practice/complete/01234567/2','POST'], ['/games','GET'],
    ['/games/best/replacement/01234567?exclude=abcdefgh','GET'], ['/forum','GET'],
    ['/forum/mute-feedback/new','POST'], ['/forum/mute-feedback/a-topic/new','POST'],
    ['/forum/delete/aPostId','POST'], ['/study','GET'], ['/study','POST'], ['/study/01234567/abcdefgh','GET'],
    ['/run/captcha/00000000?solution=e2e4','GET'], ['/notify','GET'], ['/notify/clear','POST'],
  ]) assert.equal((await request(path, method)).status, 209, `${method} ${path}`);
  for (const [path, method] of [
    ['/paste?pgn=test','POST'], ['/import','POST'],
    ['/ja','POST'], ['/ar','GET'], ['/it','GET'], ['/translation/select','GET'], ['/translation/other','POST'], ['/player','POST'], ['/player/top/network','GET'], ['/player/top/blitz','POST'],
    ['/stat/rating/distribution/network','GET'], ['/stat/rating/distribution/blitz','POST'],
    ['/export/fen.gif','POST'], ['/export/other','GET'], ['/embed/analysis','POST'], ['/embed/other','GET'],
    ['/player/search/QuietProxy','POST'], ['/player/search/a/b','GET'],
    ['/setup/hook/abcdefgh','POST'], ['/setup/ai','POST'], ['/api/challenge/friend','POST'],
    ['/api/challenge/open','POST'], ['/challenge/abcdefgh/to-friend','POST'], ['/challenge/abcdefgh/accept','GET'],
    ['/challenge','POST'], ['/rel/follow/friend','GET'], ['/rel/delete/friend','POST'],
    ['/about','POST'], ['/privacy','POST'], ['/account/preferences/engine-analysis','POST'], ['/account/preferences/network','GET'], ['/account/preferences/network','POST'], ['/account/passwd','POST'],
    ['/account/oauth/token','GET'], ['/api/account/preferences','GET'], ['/api/account/kid?v=false','POST'], ['/api/study','POST'],
    ['/api/x/streamer/youtube-pubsub?hub.challenge=security381','GET'],
    ['/api/streak/27','POST'], ['/storm','DELETE'], ['/learn','DELETE'], ['/games/atomic','GET'], ['/club/internal/games','GET'],
  ]) assert.equal((await request(path, method)).status, 404, `${method} ${path}`);
  // Owner authorization remains native; supported Arena pages reach that controller.
  for (const path of ['/tournament', '/tournament/new', '/tournament/help', '/tournament/abcdefgh', '/tournament/calendar', '/tournament/history', '/tournament/history/unique?page=2']) {
    const res = await request(path);
    assert.equal(res.status, 209, path);
    assert.equal(Buffer.from(await res.arrayBuffer()).toString(), path, path);
  }
  // Known unsupported view links proxy only the fixed notice, not their original controller.
  for (const path of ['/ublog', '/ublog/community', '/ublog/month/2026/11', '/ublog/topic/chess', '/blog',
    '/ublog/liked', '/ublog.atom', '/@/User/blog.atom', '/ublog/friends', '/ublog/User/new', '/@/User/blog', '/@/User/blog/drafts',
    '/racer', '/coach', '/tutor', '/simul', '/team/all', '/broadcast', '/tv',
    '/forum/search', '/study/search', '/games/search', '/page/forum-etiquette',
    '/report?username=User', '/inbox/User', '/account/kid', '/paste', '/import', '/player/bots',
    '/player/top/correspondence', '/stat/rating/distribution/correspondence']) {
    const res = await request(path);
    assert.equal(res.status, 209, path);
    assert.equal(Buffer.from(await res.arrayBuffer()).toString(), '/club/unsupported', path);
    assert.equal((await request(path, 'HEAD')).status, 209, 'HEAD ' + path);
  }
  for (const [path, method] of [['/insights/User', 'GET'], ['/insights/User/result/color', 'GET'],
    ['/insights/User/result/openingFamily/color:white', 'GET'], ['/insights/data/User', 'POST'],
    ['/insights/refresh/User', 'POST']]) assert.equal((await request(path, method)).status, 209, path);
  for (const [path, method] of [['/ublog/User/new', 'POST'], ['/report', 'POST'], ['/inbox/User', 'POST'], ['/account/kid', 'POST'], ['/@/User/blog', 'POST'], ['/tournament', 'POST'],
    ['/insights/data/User', 'GET'], ['/insights/refresh/User', 'GET'], ['/insights/User', 'DELETE'],
    ['/some-missing-page', 'GET'], ['/club/internal/activity', 'GET']])
    assert.equal((await request(path, method)).status, 404, path);
  for (const name of ['app-icon-512.png', 'social.png', 'favicon-32.png']) {
    const image = await request('/assets/nosweat/' + name);
    assert.equal(image.status, 200);
    assert.equal(image.headers.get('cross-origin-resource-policy'),
      name === 'favicon-32.png' ? 'same-origin' : 'cross-origin');
    await image.arrayBuffer();
  }
  console.log('NIP-05, CORS, public profile images and gateway boundary checks passed');
} finally {
  if (upstream?.listening) await new Promise(resolve => upstream.close(resolve));
  if (server?.listening) await new Promise(resolve => server.close(resolve));
  await rm(root, { recursive: true, force: true });
}
