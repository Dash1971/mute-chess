if (db.getName() !== 'nosweat') throw new Error('Expected the isolated public Mute Chess database');
db.user4.createIndex({ nostr: 1 }, { unique: true, partialFilterExpression: { nostr: { $type: 'string' } } });
db.security.createIndex({ date: 1 }, { expireAfterSeconds: 604800, name: 'nosweat_session_idle_expiry' });
db.nosweat_game.createIndex({ state: 1, human: 1 });
// Keep the frequent active-game count off the historical game collection.
db.game5.createIndex({ s: 1 }, { name: 'nosweat_active_games', partialFilterExpression: { s: { $lte: 20 } } });

db.nosweat_donation.createIndex({ userId: 1, paid: 1, expiresAt: 1 });

// Native on-demand human Chess Insights; same isolated database, no bot backfill.
db.insight.createIndex({ u: 1, d: -1 });
db.insight.createIndex({ mr: 1, p: 1, a: 1, c: 1 }, { partialFilterExpression: { mr: { $exists: true } } });
