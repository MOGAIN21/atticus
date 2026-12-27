// Fixed rules. No AI here: the same facts always give the same costs and the same suggestion.
import { ITEMS } from './data.js';
export const inr = n => '₹' + Math.round(n).toLocaleString('en-IN');
export const total = order => Object.values(order.lines).reduce((t, l) => t + l.n * l.price, 0);
export const count = o => Object.values(o).reduce((t, n) => t + n, 0);
export const name = (k, n) => `${n} ${ITEMS[k][n === 1 ? 'one' : 'many']}`;
export const short = (k, n) => `${n} ${ITEMS[k].short[n === 1 ? 0 : 1]}`;
export const list = (o, f = short) => Object.entries(o).filter(([, n]) => n).map(([k, n]) => f(k, n)).join(' and ');

/** The one decision rule. The phone and the test in tests/phone both run this same function.
 *  costs: { again, part, full } (leave out what isn't possible). f: facts AI found, which Nisha can correct.
 *  Refusing is never in here, so it can never be suggested. */
export function suggest(costs, f) {
  if (f.restNoUse) return 'full';                                          // the whole gift is ruined
  const fresh = costs.again != null && f.inTime && !f.freshNoUse && costs.again < costs.full;
  const money = costs.part != null ? 'part' : 'full';
  if (f.need && fresh) return 'again';                                     // only fresh items meet a date
  if (f.wants === 'money' || !fresh) return money;                         // no date: give what was asked for
  return costs.again <= costs[money] ? 'again' : money;                    // happy with either: the lower cost
}

/** The four choices, what each costs Nisha from here, and the one to suggest. */
export function compare(order, claim, s) {
  const bad = Object.fromEntries(Object.entries(claim.spoiled).filter(([, n]) => n)), full = total(order), all = Object.entries(order.lines).every(([k, l]) => (bad[k] || 0) >= l.n);
  const price = o => Object.entries(o).reduce((t, [k, n]) => t + n * order.lines[k].price, 0), rows = o => Object.entries(o).map(([k, n]) => [`${short(k, n)} at ${inr(order.lines[k].price)}`, n * order.lines[k].price]);
  // Items she can't make today are refunded, and the rest are still sent.
  const send = Object.fromEntries(Object.entries(bad).filter(([k]) => s.stock[k])), missing = Object.fromEntries(Object.entries(bad).filter(([k]) => !s.stock[k])), gap = price(missing);
  const inTime = s.sameDay || !claim.need, out = [];
  if (count(send)) { const make = Object.entries(send).map(([k, n]) => [`${short(k, n)} at ${inr(s.cost[k])} to make`, n * s.cost[k]]), parts = [...make, ['Packing and courier', s.courier], ...rows(missing).map(([a, c]) => ['Refund ' + a, c])];
    out.push({ id: 'again', title: `Send fresh ones${s.sameDay ? ' today' : ''}${gap ? ', refund the rest' : ''}`, sub: list(send), send, missing, refund: gap, cost: parts.reduce((t, x) => t + x[1], 0), late: !inTime, parts }); }
  if (!all) out.push({ id: 'part', title: 'Refund the spoiled items', sub: list(bad), cost: price(bad), refund: price(bad), parts: rows(bad) });
  out.push({ id: 'full', title: 'Refund everything', sub: 'The whole order', cost: full, refund: full, parts: [['Full order', full]] });
  out.push({ id: 'refuse', title: 'Refuse', sub: 'No refund, nothing sent', cost: 0, refund: 0, parts: [['Today', 0]] });
  const by = id => out.find(o => o.id === id), fresh = by('again');
  const pick = by(suggest({ again: fresh?.cost, part: by('part')?.cost, full }, { need: claim.need, inTime, wants: claim.wants, freshNoUse: claim.freshNoUse, restNoUse: claim.gift }));
  const money = claim.gift ? by('full') : by('part') || by('full');
  return { options: [pick, ...out.filter(o => o !== pick)], pick, full, money, stock: !!fresh, late: !!fresh?.late };
}
/** Riya can always take money instead, so Nisha approves the most this could cost her. */
export const planFor = (opt, cmp) => { const backup = opt.id === 'again' ? cmp.money : null; return { backup, most: Math.max(opt.cost, backup?.cost || 0) }; };

/** Chance of x or more complaints in n sales if the usual rate is p. */
export const tail = (x, n, p) => { let t = Math.pow(1 - p, n), c = 0; for (let k = 0; k < x; k++) { c += t; t *= (n - k) / (k + 1) * p / (1 - p); } return Math.max(0, 1 - c); };
/** Speaks up only when a batch is very unlikely to be plain bad luck. Settings come from tests/batch. */
export const batchAlert = (claims, sold, usual) => claims >= 3 && tail(claims, sold, usual) < .001;

/** Any amount in the message must be one that Nisha is approving, however it is written. Returns a warning, or null. */
export function checkMessage(text, allowed, full) {
  const said = [...text.matchAll(/(?:₹|\brs\.?|\binr)\s?([\d,]*\d)|([\d,]*\d)\s?(?:\/-|rupees?\b|rupaye\b|rs\b)/gi)].map(m => +(m[1] || m[2]).replace(/,/g, '')).concat([...text.matchAll(/\b(\d{1,2},\d{3}|\d{3,})\b/g)].map(m => +m[1].replace(/,/g, '')).filter(x => x !== 112)), odd = said.find(x => !allowed.includes(Math.round(x)));
  if (odd !== undefined) return `The message says ${inr(odd)}, which isn’t part of this plan.`;
  return /\b(full|poora|poore|puri|complete)\s+(refund|paise|paisa|amount|money)\b/i.test(text) && !allowed.includes(full) ? 'The message promises a full refund, which isn’t part of this plan.' : null;
}

/** Refund rating: the average points per complaint, out of 100.
 *  0 if the merchant refused, or the customer says it wasn't fair. No answer counts as fair, because the customer accepted.
 *  100 if it cost no more than what went wrong. Above that, points fall evenly, to 0 at a needless full refund.
 *  So neither refusing people nor refunding everything can raise it. Health complaints aren't scored. */
export const points = e => e.state !== 'done' || e.fair === false ? 0 : e.got.cost <= e.wrong ? 100 : Math.max(0, (e.full - e.got.cost) / (e.full - e.wrong) * 100);
export const settledWell = e => points(e) >= 80;
export function rating(past, log) {
  const now = log.filter(l => l.opt && ['done', 'refused'].includes(l.state)), n = f => now.filter(f).length, sum = past.points + now.reduce((t, l) => t + points(l), 0);
  const paidOver = l => l.state === 'done' && l.fair !== false && points(l) < 100, all = past.all + now.length, lost = past.overLost + now.filter(paidOver).reduce((t, l) => t + 100 - points(l), 0);
  return { all, well: past.well + n(settledWell), over: past.over + n(paidOver), refused: past.refused + n(l => l.state === 'refused'), no: past.no + n(l => l.state === 'done' && l.fair === false), pickle: past.pickle + n(l => l.spoiled.pickle), score: Math.round(sum / all), could: Math.round((sum + lost) / all), last: past.last };
}
