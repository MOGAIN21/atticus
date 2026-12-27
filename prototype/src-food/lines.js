// "What could happen next", written by AI and saved in advance for this demo.
// Each line lists the facts it uses. If Nisha changes one of those facts, the line may be untrue, so it is hidden.
const L = {
  riya: {
    again: { text: 'In time for the puja if it leaves by 4 pm, and could keep a six-time customer.', needs: ['need', 'inTime', 'sweets'], from: ['Puja tomorrow', 'Same city, 9 km', '6 past orders'] },
    part: { text: 'Fair, but the customer must find sweets elsewhere before tomorrow.', needs: ['need', 'sweets'], from: ['Puja tomorrow', 'Asked for money back'] },
    full: { text: 'Could calm the customer, but you’d also pay back the {fine} not reported.', needs: ['fine'], from: ['{fine} not reported', 'Asked for money back'] },
    refuse: { text: 'Looks free, but you could lose a customer who has spent ₹9,400 with you.', needs: [], from: ['6 past orders, ₹9,400', 'Photo shows the damage'] },
  },
  // The same buyer with no date to meet.
  noDate: {
    again: { text: 'The customer asked for money, so fresh boxes may not help.', needs: ['sweets'], from: ['Asked for money back', 'No date to meet'] },
    part: { text: 'Gives what the customer asked for. The {fine} not reported stay paid for.', needs: ['fine'], from: ['Asked for money back', '{fine} not reported'] },
  },
  // One gift: the rest is no use to the customer either, so the lines above would be untrue.
  gift: { again: null, part: null, full: { text: 'The rest is no use to the customer either, so less than this could feel unfair.', needs: [], from: ['It was all one gift', '6 past orders'] } },
};
export function lineFor(claim, order, opt, facts) {
  const set = { ...L[claim.story], ...(claim.need ? {} : L.noDate), ...(claim.freshNoUse ? { again: null } : {}), ...(claim.gift ? L.gift : {}) }, l = set[opt.id];
  if (!l || order.id !== claim.story || claim.wants !== 'money' || (opt.id === 'again' && opt.refund)) return null;
  const ok = { need: !!claim.need, inTime: facts.inTime, fine: facts.fine.length > 0, sweets: claim.spoiled.sweet > 0 };
  if (!l.needs.every(n => ok[n])) return null;
  const f = t => t.replaceAll('{fine}', facts.fine);
  return { text: f(l.text), from: l.from.map(f) };
}

// Messages written by AI. It leaves {items}, {r} and {b}, and the rules fill them in, so it can't promise the wrong thing.
const M = {
  again: { hi: 'Riya ji, bahut maaf kijiye. Kal puja hai, isliye hum {items} aaj shaam 7 baje tak dobara bhejna chahte hain, bilkul free.{m} Ya aap {b} wapas le sakti hain. Dopahar 2 baje tak is link par bata dijiye, kya theek rahega:',
    en: 'Riya ji, we’re so sorry. Your puja is tomorrow, so we’d like to send {items} again by 7 pm today, free of cost.{m} Or you can take {b} back instead. Please tell us by 2 pm which works for you, on this link:' },
  part: { hi: 'Riya ji, bahut maaf kijiye. Hum {items} ke {r} wapas karna chahte hain. Kuch wapas bhejne ki zaroorat nahi. Is link par bata dijiye, kya yeh theek hai:',
    en: 'Riya ji, we’re so sorry. We’d like to refund {r} for {items}. You don’t need to send anything back. Please tell us on this link if that works for you:' },
  full: { hi: 'Riya ji, bahut maaf kijiye. Hum aapke poore {r} wapas karna chahte hain. Kuch wapas bhejne ki zaroorat nahi. Is link par bata dijiye, kya yeh theek hai:',
    en: 'Riya ji, we’re so sorry. We’d like to refund your full {r}. You don’t need to send anything back. Please tell us on this link if that works for you:' },
  // When the date is gone or can't be met, the AI's version would be untrue, so a plain one is used.
  plain: { hi: 'Riya ji, bahut maaf kijiye. Hum {items} dobara bhejna chahte hain, bilkul free.{m} Ya aap {b} wapas le sakti hain. Is link par bata dijiye, kya theek rahega:',
    en: 'Riya ji, we’re so sorry. We’d like to send {items} again, free of cost.{m} Or you can take {b} back instead. Please tell us which works for you, on this link:' },
};
const SW = { hi: { sweet: n => `${n} mithai ${n === 1 ? 'ka dabba' : 'ke dabbe'}`, pickle: n => `achaar ki ${n} jar`, and: ' aur ' }, en: { sweet: n => `${n} sweet ${n === 1 ? 'box' : 'boxes'}`, pickle: n => `${n} pickle jar${n === 1 ? '' : 's'}`, and: ' and ' } };
export const itemsIn = (o, lang) => Object.entries(o).filter(([, n]) => n).map(([k, n]) => SW[lang][k](n)).join(SW[lang].and);
export const missingIn = (opt, lang, inr) => !opt.refund || !opt.missing ? '' : lang === 'hi' ? `Abhi ${itemsIn(opt.missing, lang)} stock mein nahi hai, isliye uske ${inr(opt.refund)} wapas karenge.` : `We’re out of ${itemsIn(opt.missing, lang)}, so we’ll refund ${inr(opt.refund)} for that.`;
export function messageFor(claim, opt, inTime, inr, backup) {
  if (opt.id === 'refuse') return { ai: false, text: `Riya ji, we’ve looked at your order again, and we can’t offer a refund this time. Reason: ${(claim.why || '…').toLowerCase()}. If you think this is wrong, please reply here and we’ll look again.` };
  const plain = opt.id === 'again' && !(claim.need && inTime), t = (plain ? M.plain : M[opt.id])[claim.lang], m = missingIn(opt, claim.lang, inr);
  return { ai: !plain, text: t.replaceAll('{items}', itemsIn(opt.send || claim.spoiled, claim.lang)).replaceAll('{m}', m && ' ' + m).replaceAll('{r}', inr(opt.refund)).replaceAll('{b}', backup ? inr(backup.refund) : '') };
}
// Fixed wording for everyone else who bought from a batch on hold.
export const OTHERS = { hi: (shop, d) => `${shop}: 18 Dec ko pack hua aam ka achaar please mat khaiye. Agar kisi ki tabiyat theek nahi hai to doctor ko dikhaiye. Hum aapko paise wapas karne ke liye call karenge.`.replace('18 Dec', d), en: (shop, d) => `${shop}: please don’t eat the mango pickle packed on ${d}. If anyone feels unwell, see a doctor. We’ll call you about a refund.` };
// Health messages are never written by AI. The wording is fixed.
export const SAFETY = {
  hi: b => `${b} ji, please beti ko turant doctor ko dikhaiye, ya emergency ke liye 112 par call kijiye. Achaar bilkul mat khaiye, aur jar sambhal ke rakhiye taaki doctor dekh sakein. Main aapko abhi call kar rahi hoon.`,
  en: b => `${b} ji, please take your daughter to a doctor right away, or call 112 in an emergency. Please don’t eat any more of the pickle, and keep the jar so the doctor can check it. I’m calling you now.`,
};
