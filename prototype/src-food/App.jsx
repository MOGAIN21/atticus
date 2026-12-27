import React, { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { AnimatePresence, motion, useReducedMotion, MotionConfig } from 'framer-motion';
import { Switch, BottomSheet, BottomSheetHeader, BottomSheetBody,
  ArrowLeftIcon, ShareIcon, CheckIcon, HomeIcon, PackageIcon, UserIcon, TransactionsIcon, QRCodeIcon, PaymentLinksIcon, PaymentPagesIcon, MoreHorizontalIcon, ClockIcon, SparklesIcon, ZoomInIcon, InfoIcon, CloseIcon, RupeeIcon, LinkIcon, LockIcon, AlertTriangleIcon, PhoneIcon } from '@razorpay/blade/components';
import { ORDERS, STORIES, DEFAULTS, SHOP, BATCH, ITEMS, LIMIT, LEARN, MONTH } from './data.js';
import { compare, planFor, batchAlert, checkMessage, inr, total, list, short, name, count, rating } from './rules.js';
import { lineFor, messageFor, itemsIn, missingIn, SAFETY, OTHERS } from './lines.js';
import { Shot, Voice, Icon } from './ui.jsx';

const Btn = ({ sec, small, red, disabled, onClick, children }) => <button className={'btn ' + (sec ? 'sec ' : '') + (red ? 'red ' : '') + (small ? 'small' : '')} disabled={disabled} onClick={onClick}>{children}</button>;
const Chips = ({ label, value, onChange, items }) => <div className="chips" role="radiogroup" aria-label={label}>{items.map(([k, t]) => <button key={String(k)} role="radio" aria-checked={value === k} className={'chip ' + (value === k ? 'sel' : '')} onClick={() => onChange(k)}>{t}</button>)}</div>;
// Each screen says what its main action is, so the buttons beside the phone can do the same thing.
const Next = createContext(null), Time = createContext({});
const useNext = (key, label, fn) => { const set = useContext(Next); useEffect(() => { set(key, label, fn); }); };
const clock = ms => { const x = Math.max(0, Math.round(ms / 1000)); return `${Math.floor(x / 60)}:${String(x % 60).padStart(2, '0')}`; };
const framed = window.parent !== window;
const fineOf = (order, bad) => Object.fromEntries(Object.entries(order.lines).map(([k, l]) => [k, l.n - (bad[k] || 0)]));
const factsOf = (order, claim, set) => ({ inTime: set.sameDay, fine: list(fineOf(order, claim.spoiled)) });
// The home screen offers one of these only when a story has nothing left to do.
const ENDS = ['See a health complaint', 'See the spoiled order'];
const blank = (story, S) => ({ story, order: S.order, spoiled: { ...S.says }, wants: S.wants, need: S.need, freshNoUse: false, gift: false, lang: 'hi', option: null, text: null, why: null, edits: {} });
const readEvents = S => [S.photo && { key: 'ai-photo', who: 'AI', text: `Saw ${list(S.photo.spoiled)} spoiled in the photo` }, { key: 'ai-words', who: 'AI', text: S.unwell ? 'Read that someone is unwell after eating' : `Heard: ${list(S.says)} spoiled, wants money back` }, S.need && { key: 'ai-need', who: 'AI', text: 'Found a date: puja tomorrow' }, S.need && { key: 'in-time', who: 'Rules', text: 'Fresh ones can arrive before the puja' }].filter(Boolean);

export default function App() {
  const [story, setStory] = useState('riya'), [screen, setScreen] = useState('home');
  const [claim, setClaim] = useState(null), [log, setLog] = useState([]); // log: one entry per claim Nisha has acted on
  const [set, setSet] = useState(DEFAULTS), [batch, setBatch] = useState(null);
  const [ev, setEv] = useState([]), [time, setTime] = useState({}), [acts, setActs] = useState(0);
  const [toast, setToast] = useState(null), [share, setShare] = useState(false), [label, setLabel] = useState(null), next = useRef({});
  const S = STORIES[story], entry = log.find(l => l.story === story);
  const say = (key, who, text) => setEv(e => e.find(x => x.key === key && x.text === text) ? e : [...e, { key, who, text }]);
  const patch = p => setClaim(c => ({ ...c, ...p })), update = p => setLog(l => l.map(x => x.story === story ? { ...x, ...p } : x));
  const start = id => { setStory(id); setClaim(null); setShare(false); setLog(l => l.filter(x => x.story !== id)); setTime({}); setEv([]); setActs(0); setBatch(null); setScreen('home'); };

  const here = share ? 'share' : screen, hereRef = useRef(here); hereRef.current = here;
  const setNext = (key, l, fn) => { if (key === hereRef.current) { next.current = { key, fn }; setLabel(l); } };
  useEffect(() => { const f = e => { if (STORIES[e.data?.go]) start(e.data.go); if (e.data?.jump !== undefined) jumpRef.current(e.data.jump); if (e.data?.next && next.current.key === hereRef.current) next.current.fn?.(); }; addEventListener('message', f); return () => removeEventListener('message', f); }, []);
  useEffect(() => { if (!toast) return; const t = setTimeout(() => setToast(null), 2200); return () => clearTimeout(t); }, [toast]);

  const order = claim && ORDERS.find(o => o.id === claim.order);
  const cmp = useMemo(() => order && order.id === S.order && !S.unwell && count(claim.spoiled) ? compare(order, claim, set) : null, [order, claim?.spoiled, claim?.wants, claim?.need, claim?.freshNoUse, claim?.gift, set]);
  const opt = cmp && (cmp.options.find(o => o.id === claim.option) || cmp.pick);
  const receive = () => { setShare(false); setActs(1); setTime({ t0: Date.now() }); say('share', 'Merchant', `Shared ${S.photo ? 'the photo and voice note' : 'the message'}`); readEvents(S).forEach(x => say(x.key, x.who, x.text)); setClaim(blank(story, S)); setScreen('reading'); };

  const entryFor = (c, o, x, ms) => { const plan = planFor(o, x), facts = factsOf(ORDERS.find(q => q.id === c.order), c, set); return { story: c.story, buyer: S.buyer, order: c.order, opt: o, backup: plan.backup, most: plan.most, full: x.full, wrong: x.money.cost, spoiled: c.spoiled, need: c.need, byTwo: o.id === 'again' && !!c.need && set.sameDay, lang: c.lang, line: lineFor(c, ORDERS.find(q => q.id === c.order), o, facts), backLine: plan.backup && lineFor(c, ORDERS.find(q => q.id === c.order), plan.backup, facts), changed: o !== x.pick, why: c.why, ms, state: o.id === 'refuse' ? 'refused' : 'sent', got: null }; };
  const approve = () => {
    const t1 = Date.now(), e = entryFor(claim, opt, cmp, time.t0 ? t1 - time.t0 : null);
    say('approve', 'Merchant', opt.id === 'refuse' ? 'Refused the claim' : `Approved the plan. It can cost at most ${inr(e.most)}`); if (opt.id !== 'refuse') say('sent', 'Rules', 'Sent the customer one link by SMS');
    setActs(2); setLog(l => [e, ...l.filter(x => x.story !== story)]); setTime(t => ({ ...t, t1 })); setScreen('sent');
  };
  const skip = () => { const t1 = Date.now(); say('approve', 'Merchant', 'Already agreed with the customer on WhatsApp, so skipped the link'); setActs(2); setLog(l => [{ ...entryFor(claim, opt, cmp, time.t0 ? t1 - time.t0 : null), state: 'answered', got: opt }, ...l.filter(x => x.story !== story)]); setTime(t => ({ ...t, t1 })); setScreen('confirm'); };
  const answer = got => { // from the customer's page: an option, or 'talk', or 'unwell'
    if (got === 'unwell') { say('answer', 'Customer', 'Said someone feels unwell'); say('stop', 'Rules', 'Stopped the plan and alerted the merchant'); update({ state: 'unwell' }); }
    else if (got === 'more') { say('answer', 'Customer', 'Said more items are spoiled'); update({ state: 'more' }); }
    else if (got === 'talk') { say('answer', 'Customer', 'Neither works. Asked for a call'); update({ state: 'talk' }); }
    else { say('answer', 'Customer', `Chose: ${got.id === 'again' ? 'fresh ones today' : inr(got.refund) + ' back'}`); update({ state: 'answered', got }); }
    setScreen('home');
  };
  const confirm = () => { say('confirm', 'Merchant', entry.got.refund ? `Sent ${inr(entry.got.refund)}` : 'Confirmed: pack and book the courier'); setActs(3); update({ state: 'done' }); setScreen('done'); };
  const closeSafety = () => { say('safety', 'Merchant', 'Sent the safety message and is calling'); say('hold', 'Rules', `Put the ${BATCH.date} pickle batch on hold`); setActs(2); setBatch('hold'); setTime(t => ({ ...t, t1: Date.now() })); setLog(l => [{ story, buyer: S.buyer, order: S.order, state: 'safety', got: null, opt: null }, ...l.filter(x => x.story !== story)]); setScreen('safe'); };
  const warnOthers = () => { say('others', 'Merchant', `Warned everyone who bought the ${BATCH.date} pickle`); setBatch('warned'); };
  const flag = () => setLog(l => l.find(x => x.story === story) ? l : [{ story, buyer: S.buyer, order: S.order, state: 'unwell', got: null, opt: null }, ...l]); // saved as soon as it opens

  const kabir = story === 'kabir', st = entry?.state;
  const i = kabir ? (share ? 0 : { home: st === 'safety' ? 2 : st ? 1 : 0, chat: 0, reading: 1, safety: 1, safe: 2 }[screen]) : share ? 0 : { home: ['answered', 'done', 'talk', 'more', 'unwell'].includes(st) ? 5 : st ? 4 : 0, chat: 0, reading: 1, facts: 1, decide: 2, plan: 3, sent: 3, buyer: 4, confirm: 5, done: 5, safety: 5, safe: 5, refused: 3 }[screen];

  // Used by the step list beside the phone: open any step with the claim already filled in.
  const jump = to => {
    if (to === 0) return start(story);
    const c = blank(story, S), ord = ORDERS.find(o => o.id === S.order), base = [{ key: 'open', who: 'Merchant', text: 'Opened the complaint' }, { key: 'share', who: 'Merchant', text: `Shared ${S.photo ? 'the photo and voice note' : 'the message'}` }, ...readEvents(S)], rest = log.filter(x => x.story !== story);
    setShare(false); setTime({}); setBatch(null); setClaim(c);
    if (kabir) { setActs(to === 1 ? 1 : 2); setEv(to === 1 ? base : [...base, { key: 'safety', who: 'Merchant', text: 'Sent the safety message and is calling' }, { key: 'hold', who: 'Rules', text: `Put the ${BATCH.date} pickle batch on hold` }]); if (to === 2) setBatch('hold'); setLog(to === 2 ? [{ story, buyer: S.buyer, order: S.order, state: 'safety', got: null, opt: null }, ...rest] : rest); return setScreen(to === 1 ? 'safety' : 'safe'); }
    const x = compare(ord, c, set), e = entryFor(c, x.pick, x, null), got = x.pick;
    setActs(to < 4 ? 1 : 2);
    setEv([...base, ...(to > 1 ? [{ key: 'priced', who: 'Rules', text: `Worked out what ${x.options.length} choices cost` }, { key: 'ai-lines', who: 'AI', text: 'Wrote what could happen next for each one' }] : []), ...(to > 3 ? [{ key: 'approve', who: 'Merchant', text: `Approved the plan. It can cost at most ${inr(e.most)}` }, { key: 'sent', who: 'Rules', text: 'Sent the customer one link by SMS' }] : []), ...(to > 4 ? [{ key: 'answer', who: 'Customer', text: got.id === 'again' ? 'Chose: fresh ones today' : `Chose: ${inr(got.refund)} back` }] : [])]);
    setLog(to > 3 ? [{ ...e, ...(to > 4 ? { state: 'answered', got } : {}) }, ...rest] : rest);
    setScreen([null, 'facts', 'decide', 'plan', 'buyer', 'confirm'][to]);
  };
  const jumpRef = useRef(jump); jumpRef.current = jump;

  const seen = claim && screen !== 'reading', got = entry?.got;
  const stats = { asked: seen ? (S.unwell ? 'Help' : 'Money back') : null, need: seen ? (S.unwell ? 'A doctor' : claim.gift ? 'Ruined gift' : claim.need ? 'Puja tomorrow' : 'No date') : null, cost: S.unwell ? null : got ? got.cost : entry?.opt ? entry.opt.cost : seen && opt ? opt.cost : null, full: S.unwell ? null : cmp?.full ?? null, sent: st === 'done' ? got.refund : 0, st: st ?? null, pick: (entry?.opt ?? opt)?.id ?? null, acts, t0: time.t0 ?? null, t1: time.t1 ?? null };
  useEffect(() => { if (framed) window.parent.postMessage({ at: { i, story, next: label, end: ENDS.includes(label), stats, ev } }, '*'); }, [i, story, label, ev, JSON.stringify(stats)]);
  const ctx = { say, S, story, claim, patch, order, cmp, opt, set, setSet, entry, log, setScreen, setShare, setToast, receive, approve, skip, warnOthers, flag, answer, confirm, closeSafety, start, batch, setBatch, update };
  const Now = { home: Home, chat: Chat, reading: Reading, facts: Facts, decide: Decide, plan: Plan, sent: Sent, buyer: Buyer, confirm: Confirm, done: Done, safety: Safety, safe: Safe, claims: Claims, settings: Settings, rating: Rating }[screen];
  return <Next.Provider value={setNext}><Time.Provider value={time}><MotionConfig reducedMotion="user"><div className={'app ' + (screen === 'chat' ? 'wa-on' : '')}>
    {framed && !location.hash.includes('bare') && <div className="status" aria-hidden="true"><span>11:12</span><i /><span className="bars"><b /><b /><b /><em /></span></div>}
    <AnimatePresence mode="wait" initial={false}>
      <motion.div key={screen + story} className="screen" initial={{ opacity: 0, x: 26 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -14 }} transition={{ duration: .2, ease: 'easeOut' }}><Now {...ctx} /></motion.div>
    </AnimatePresence>
    <AnimatePresence>{share && <ShareSheet key="s" n={share} close={() => setShare(false)} go={receive} />}</AnimatePresence>
    {toast && <div className="toast" role="status" key={toast}>{toast}</div>}
  </div></MotionConfig></Time.Provider></Next.Provider>;
}

/* ---------- WhatsApp ---------- */
function Chat({ say, S, setShare, setScreen, entry }) {
  const calm = useReducedMotion(), voice = S.kind === 'voice', [n, setN] = useState(calm ? 9 : 1), [sel, setSel] = useState({}), end = useRef(null), all = S.photo ? 3 : 2;
  useEffect(() => { say('open', 'Merchant', 'Opened the complaint'); }, []);
  useEffect(() => { if (n < all) { const t = setTimeout(() => setN(n + 1), 900); return () => clearTimeout(t); } }, [n]);
  useEffect(() => { let box = end.current?.parentElement; box?.scrollTo({ top: box.scrollHeight, behavior: calm ? 'auto' : 'smooth' }); }, [n]);
  const tog = k => setSel(s => ({ ...s, [k]: !s[k] })), num = Object.values(sel).filter(Boolean).length, needed = S.photo ? sel.photo && sel.words : sel.words;
  useNext('chat', n < all ? null : 'Select and share', () => { setSel({ photo: !!S.photo, words: true }); setTimeout(() => setShare(all - 1), 550); });
  const Msg = ({ k, children, time, wide }) => <motion.div className={`msg ${k && sel[k] ? 'sel' : ''}`} initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }}>
    <div className={'bubble ' + (wide ? 'wide' : '')} {...(k ? { role: 'button', tabIndex: 0, 'aria-pressed': !!sel[k], 'aria-label': 'Select ' + (k === 'photo' ? 'the photo' : 'the message'), onClick: () => tog(k), onKeyDown: e => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), tog(k)) } : {})}>{children}<time>{time}</time></div>
    {k && sel[k] && <span className="tick" aria-hidden="true"><CheckIcon size="small" color="surface.icon.staticWhite.normal" /></span>}</motion.div>;
  return <div className="wa">
    <div className="wa-top">{num ? <><button className="ib" aria-label="Clear selection" onClick={() => setSel({})}><CloseIcon color="surface.icon.staticWhite.normal" size="large" /></button><b>{num}</b><span className="sp" /><button className="sharebtn" onClick={() => needed ? setShare(num) : tog(sel.photo ? 'words' : 'photo')}><ShareIcon color="surface.icon.staticWhite.normal" size="medium" />Share</button></>
      : <><button className="ib" aria-label="Back" onClick={() => setScreen('home')}><ArrowLeftIcon color="surface.icon.staticWhite.normal" size="large" /></button><span className="ava">{S.buyer[0]}</span><div><b>{S.buyer}</b><small>your customer, online</small></div></>}</div>
    <div className="wa-body"><p className="wa-day">Today</p>
      {Msg({ time: '11:08 am', children: S.photo ? 'Hi, parcel aa gaya' : 'Hello, urgent hai' })}
      {S.photo && n > 1 && Msg({ k: 'photo', time: '11:09 am', wide: true, children: <div style={{ height: 220, margin: '-3px -6px 0', borderRadius: 9, overflow: 'hidden' }}><Shot rings={false} /></div> })}
      {n >= all && Msg({ k: 'words', time: '11:10 am', wide: voice, children: voice ? <Voice tone="#0B8A6A" /> : S.text })}
      <div ref={end} /></div>
    {n >= all && <motion.p className="wa-tip" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>{needed ? 'Now tap Share' : !S.photo ? 'Tap the message to select it' : num ? `Add the ${sel.photo ? 'voice note' : 'photo'}, then tap Share` : 'Tap the photo and the voice note'}</motion.p>}
    <div className="wa-bar"><div className="fake">Message</div></div></div>;
}
function ShareSheet({ n, close, go }) {
  const first = useRef(null); useNext('share', 'Share to Razorpay', go);
  useEffect(() => { first.current?.focus({ preventScroll: true }); const f = e => e.key === 'Escape' && close(); addEventListener('keydown', f); return () => removeEventListener('keydown', f); }, []);
  return <motion.div className="veil" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={close}>
    <motion.div className="share" role="dialog" aria-label="Share" onClick={e => e.stopPropagation()} initial={{ y: 260 }} animate={{ y: 0 }} exit={{ y: 260 }} transition={{ type: 'spring', damping: 30, stiffness: 320 }}>
      <i className="grab" /><h2>Share {n} {n === 1 ? 'item' : 'items'}</h2>
      <div className="apps"><button ref={first} className="rz" onClick={go}><span>₹</span>Razorpay</button>{[['Email', '#7B8794'], ['Files', '#9AA5B1'], ['Notes', '#7B8794']].map(([a, c]) => <div key={a} className="other" aria-hidden="true"><span style={{ background: c }}>{a[0]}</span>{a}</div>)}</div>
    </motion.div></motion.div>;
}

/* ---------- Razorpay-style app ---------- */
const Bar = ({ title, back }) => <header className="bar">{back && <button className="ib" aria-label="Back" onClick={back}><ArrowLeftIcon size="large" color="surface.icon.gray.normal" /></button>}<h1>{title}</h1><span className="sp" /><Timer /></header>;
function Timer() { const { t0, t1 } = useContext(Time), [, tick] = useState(0); useEffect(() => { if (!t0 || t1) return; const t = setInterval(() => tick(x => x + 1), 500); return () => clearInterval(t); }, [t0, t1]); return t0 && !t1 ? <span className="timer" title="Time since you shared the complaint"><ClockIcon size="small" color="surface.icon.gray.muted" />{clock(Date.now() - t0)}</span> : null; }
const Foot = ({ children }) => <footer className="foot">{children}</footer>;
const Note = ({ tone, children }) => <motion.div className={'note ' + tone} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}><InfoIcon size="medium" color={tone === 'notice' ? 'feedback.icon.notice.intense' : 'feedback.icon.positive.intense'} /><p>{children}</p></motion.div>;
const Spark = () => <SparklesIcon size="medium" color="surface.icon.primary.normal" />;
const Thumb = ({ k, bad }) => <span className={'thumb ' + k}><Icon k={k} bad={bad} /></span>;

function Reading({ S, setScreen }) {
  const calm = useReducedMotion(), [k, setK] = useState(0); useNext('reading', null, null);
  const rows = S.unwell ? [['Reading the message', ['n', '1 pickle jar']], ['Is anyone unwell?', ['r', 'Yes']]] : [['Looking at the photo', ['g', '3 items spoiled']], ['Listening to the voice note', ['b', 'Wants money back']], ['Any date to meet?', ['b', 'Puja tomorrow']], ['Finding the order', ['n', '₹1,800, 22 Dec']]];
  useEffect(() => { const t = setTimeout(() => k < rows.length ? setK(k + 1) : setScreen(S.unwell ? 'safety' : 'facts'), k < rows.length ? (calm ? 250 : 850) : 650); return () => clearTimeout(t); }, [k]);
  return <div className="reading" role="status"><div className={'scan ' + (S.photo ? '' : 'words')}>{S.photo ? <Shot rings={false} tag={false} /> : <p>“{S.text}”</p>}{k < rows.length && <motion.i animate={calm ? {} : { top: ['0%', '96%', '0%'] }} transition={{ duration: 2.4, repeat: Infinity, ease: 'easeInOut' }} />}</div>
    <h2>Reading the complaint</h2><p className="muted">Safety is checked before money.</p>
    <ul>{rows.map(([r, [c, t]], i) => <li key={r} className={i < k ? 'ok' : i === k ? 'now' : ''}><span>{i < k && <CheckIcon size="small" color="surface.icon.staticWhite.normal" />}</span><em>{r}</em>{i < k && <motion.b className={'pill ' + (c === 'r' ? 'a' : c)} initial={{ opacity: 0, scale: .7 }} animate={{ opacity: 1, scale: 1 }}>{t}</motion.b>}</li>)}</ul></div>;
}

function Facts({ say, claim, patch, order, set, setScreen, S }) {
  const [zoom, setZoom] = useState(false), [pick, setPick] = useState(false), right = order.id === S.order, ed = claim.edits, any = count(claim.spoiled) > 0;
  const edit = (k, v, text) => { say('edit', 'Merchant', text); patch({ ...v, option: null, text: null, edits: { ...ed, [k]: true } }); };
  const step = (k, d) => { const n = (claim.spoiled[k] || 0) + d; edit(k, { spoiled: { ...claim.spoiled, [k]: n } }, `Changed it to ${short(k, n)} spoiled`); };
  const gap = Object.entries(S.says).find(([k, n]) => right && !ed[k] && n !== (S.photo.spoiled[k] || 0));
  useNext('facts', right && any ? 'Compare the choices' : right ? '!Mark a spoiled item on the phone' : '!Pick the right order on the phone', () => setScreen('decide'));
  return <><Bar title="What went wrong" back={() => setScreen('chat')} /><div className="body">
    <div className="need"><div><span>The customer asked for</span><b>{{ money: 'Money back', fresh: 'Fresh ones', unsure: 'Not said yet' }[claim.wants]}</b></div><div><span>What the customer needs</span><b>{claim.gift ? 'The whole gift was ruined' : claim.freshNoUse ? 'Fresh ones are no use now' : claim.need ? S.needText : 'No date to meet'}</b></div></div>
    <button className="shot" onClick={() => setZoom(true)} aria-label="See the photo larger"><Shot /><span className="zoom"><ZoomInIcon size="medium" color="surface.icon.staticWhite.normal" /></span></button>
    <p className="sees"><Spark /><span>{S.photo.sees}</span></p>
    <section className="facts" aria-label="What the AI understood"><p className="label">Spoiled items. Change anything that’s wrong.</p>
      {right && Object.entries(order.lines).map(([k, l]) => <div className="itemrow" key={k}><Thumb k={k} bad={claim.spoiled[k] > 0} /><span className="grow"><b>{k === 'sweet' ? 'Sweet boxes' : 'Pickle jar'}</b><small>{ed[k] ? 'You changed this' : k === gap?.[0] ? `The customer says ${gap[1]}, photo shows ${S.photo.spoiled[k]}` : 'Photo and voice note'}</small></span>
        <div className="stepper"><button aria-label={`One less ${ITEMS[k].short[0]}`} disabled={!claim.spoiled[k]} onClick={() => step(k, -1)}>−</button><b aria-live="polite">{claim.spoiled[k] || 0} of {l.n}</b><button aria-label={`One more ${ITEMS[k].short[0]}`} disabled={claim.spoiled[k] >= l.n} onClick={() => step(k, 1)}>+</button></div></div>)}
      {gap && <p className="past">One photo can miss a box, so I’ve used the customer’s count. It adds {inr(set.cost[gap[0]] * Math.abs(gap[1] - S.photo.spoiled[gap[0]]))} if you send it, or {inr(order.lines[gap[0]].price * Math.abs(gap[1] - S.photo.spoiled[gap[0]]))} if the customer takes money. You can change it.</p>}</section>
    <div className="said"><p className="label">The customer’s voice note</p><Voice /><p className="quote">“{S.text}”</p><p className="muted small">{S.en}</p></div>
    <section className="facts"><div className="rowhead"><span style={{ fontWeight: 600, fontSize: 15 }}>Needed by</span></div><div style={{ marginTop: 10 }}><Chips label="Needed by" value={claim.freshNoUse ? 'nouse' : claim.need ? 'puja' : 'none'} onChange={v => edit('need', { need: v === 'puja' ? 'puja' : null, freshNoUse: v === 'nouse' }, `Changed it to: ${{ puja: 'needed for tomorrow’s puja', none: 'no date', nouse: 'fresh ones are no use now' }[v]}`)} items={[['puja', 'Tomorrow’s puja'], ['none', 'No date'], ['nouse', 'Fresh ones are no use']]} /></div>
      <div className="rowhead" style={{ marginTop: 16 }}><span style={{ fontWeight: 600, fontSize: 15 }}>Can the customer still use the rest?</span></div><div style={{ marginTop: 10 }}><Chips label="Can the customer still use the rest?" value={claim.gift ? 'no' : 'yes'} onChange={v => edit('gift', { gift: v === 'no' }, v === 'no' ? 'Marked it as one ruined gift' : 'Changed it to: the rest is usable')} items={[['yes', 'Yes'], ['no', 'No, it was one gift']]} /></div></section>
    <div className="orderline"><Thumb k={Object.keys(order.lines)[0]} /><span className="grow"><b>{order.buyer}’s order (customer), {inr(total(order))}</b><small>Paid {order.paid} by {order.via}. {order.past.orders ? `${order.past.orders} past orders, ${inr(order.past.spent)}, no earlier complaints` : 'First order'}. {order.far}</small></span><button onClick={() => setPick(true)}>Change</button></div>
    {!right && <Note tone="notice">The customer talks about sweets and pickle, but this order is {list(Object.fromEntries(Object.entries(order.lines).map(([k, l]) => [k, l.n])))} for {order.buyer}.</Note>}
  </div><Foot><Btn disabled={!right || !any} onClick={() => setScreen('decide')}>Compare the choices</Btn>{!any && <small>Mark at least one spoiled item.</small>}</Foot>
  <BottomSheet isOpen={zoom} onDismiss={() => setZoom(false)}><BottomSheetHeader title="The customer’s photo" /><BottomSheetBody><div className="shot full" style={{ aspectRatio: '3/4' }}><Shot /></div></BottomSheetBody></BottomSheet>
  <BottomSheet isOpen={pick} onDismiss={() => setPick(false)}><BottomSheetHeader title="Which order is this?" /><BottomSheetBody><div className="app sheetlist" style={{ height: 'auto' }}>{ORDERS.map(o => <button key={o.id} className={'order ' + (o.id === order.id ? 'on' : '')} onClick={() => { patch({ order: o.id, option: null, text: null }); setPick(false); }}><Thumb k={Object.keys(o.lines)[0]} /><span className="grow"><b>{o.buyer}</b><small>{list(Object.fromEntries(Object.entries(o.lines).map(([k, l]) => [k, l.n])))}</small><small>Paid {o.paid} by {o.via}</small></span><b className="amt">{inr(total(o))}</b><i className="dot" /></button>)}</div></BottomSheetBody></BottomSheet></>;
}

function Decide({ say, claim, patch, order, cmp, opt, set, setScreen }) {
  const facts = factsOf(order, claim, set), [open, setOpen] = useState(false); // details open on the first tap, so all four choices fit on one screen
  useEffect(() => { say('priced', 'Rules', `Worked out what ${cmp.options.length} choices cost`); say('ai-lines', 'AI', 'Wrote what could happen next for each one'); }, []);
  useNext('decide', opt.id === 'refuse' ? 'Continue with refusing' : `Continue with ${inr(opt.cost)}`, () => setScreen('plan'));
  const why = { again: 'Costs least of the choices that solve the customer’s problem', part: claim.freshNoUse ? 'Fresh ones are no use to the customer now' : !claim.need ? 'Gives what the customer asked for' : cmp.late ? 'Fresh ones can’t arrive in time' : !cmp.stock ? 'You have nothing fresh to send' : 'Costs less than sending fresh ones', full: claim.gift ? 'It was one gift, and it’s ruined' : cmp.late ? 'Fresh ones can’t arrive in time' : 'Everything arrived spoiled' }[cmp.pick.id];
  return <><Bar title="What should you do?" back={() => setScreen('facts')} /><div className="body">
    <div role="radiogroup" aria-label="Your choices">{cmp.options.map((o, i) => { const on = o === opt, s = o === cmp.pick, l = lineFor(claim, order, o, facts); return <motion.button layout="position" key={o.id} role="radio" aria-checked={on} className={`opt ${on ? 'on' : ''} ${s ? 'best' : ''} ${o.id === 'refuse' ? 'risk' : ''}`} onClick={() => { setOpen(o !== opt || !open); if (o !== opt) say('compare', 'Merchant', `Looked at: ${o.title.toLowerCase()}, ${inr(o.cost)}`); patch({ option: o.id, text: null, why: null }); }} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * .08 }}>
      {s && <span className="pill g">Suggested</span>}
      <span className="opt-top"><span className="grow"><b>{o.title}</b>{(s || o.late) && <small>{s ? why : o.sub}</small>}</span><span className="cost"><b>{inr(o.cost)}</b><small>today</small></span></span>
      {l ? <span className="hint"><Spark /><span>{l.text}</span></span> : <span className="hint off"><InfoIcon size="medium" color="surface.icon.gray.muted" /><span>{o.late ? `Takes ${set.slowDays} days, so it misses the puja.` : o.id === 'again' && claim.freshNoUse ? 'The customer has no use for fresh ones now.' : o.id === 'again' && o.cost >= cmp.full ? 'This costs more than a full refund.' : claim.gift ? 'The rest is no use to the customer, so this may not be enough.' : 'You changed the facts, so I’m showing the cost only.'}</span></span>}
      <AnimatePresence initial={false}>{on && open && <motion.span className="parts" initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}>{l && <span className="from">{l.from.map(f => <em key={f}>{f}</em>)}</span>}{o.cost > 0 && o.parts.map(([a, c]) => <span key={a}><small>{a}{o.id === 'again' && /pickle.*to make/.test(a) ? `, ${BATCH.newer} batch` : ''}</small><small>{inr(c)}</small></span>)}</motion.span>}</AnimatePresence>
    </motion.button>; })}</div>
    <p className="past">Costs come from fixed rules. AI writes the lines. They say what could happen, not what will.</p>
  </div><Foot><Btn onClick={() => setScreen('plan')}>{opt.id === 'refuse' ? 'Continue with refusing' : `Continue with ${inr(opt.cost)}`}</Btn></Foot></>;
}

const WHY_CHANGED = ['I know this customer', 'Easier for me', 'Suggestion was wrong'], WHY_NO = ['Already settled', 'Not our item', `Past our ${LIMIT}-day limit`];
function Plan({ say, claim, patch, order, cmp, opt, set, setScreen, approve, skip }) {
  const facts = factsOf(order, claim, set), plan = planFor(opt, cmp), no = opt.id === 'refuse', m = messageFor(claim, opt, facts.inTime, inr, plan.backup), byTwo = opt.id === 'again' && claim.need && facts.inTime, text = claim.text ?? m.text, edited = claim.text != null;
  const warn = text.trim() ? checkMessage(text, [opt.refund, plan.backup?.refund].filter(Boolean), cmp.full) : null, ok = text.trim() && !warn && (!no || claim.why), cta = no ? 'Refuse the claim' : 'Approve and send the link';
  useEffect(() => { if (m.ai && !edited) say('ai-msg', 'AI', 'Wrote the message to the customer'); }, []);
  useNext('plan', ok ? cta : no && !claim.why ? '!Pick a reason on the phone' : '!Check the message on the phone', approve);
  return <><Bar title={no ? 'Before you refuse' : 'Approve the plan'} back={() => setScreen('decide')} /><div className="body">
    {no ? <><Note tone="notice">The photo shows spoiled items, and the customer has ordered from you {order.past.orders} times before.</Note><section className="learn"><p className="label">Why are you refusing?</p><Chips label="Reason for refusing" value={claim.why} onChange={why => patch({ why, text: null })} items={WHY_NO.filter(x => !x.startsWith('Past') || order.days > LIMIT).map(x => [x, x])} /><p className="muted small">The customer will see this reason.</p></section></>
      : <section className="group" style={{ paddingBottom: 14 }}><p className="label">The plan</p>
        <div className="planrow"><span className="n">1</span><span className="grow">The customer gets one link, and can pick <b>{opt.id === 'again' ? `fresh ones${set.sameDay ? ' today' : ''}${opt.refund ? ` plus ${inr(opt.refund)}` : ''}` : inr(opt.refund) + ' back'}</b>{plan.backup && <> or <b>{inr(plan.backup.refund)} back</b></>}{byTwo ? ' until 2 pm. After that, the link offers money only' : ''}.</span></div>
        <div className="planrow"><span className="n">2</span><span className="grow">You confirm the customer’s choice with one tap. Until then, no money moves and nothing is packed.</span></div>
        <div className="sum" style={{ marginTop: 6 }}><span className="grow"><b>{plan.backup ? 'Likely cost' : 'Cost'} {inr(opt.cost)}</b><small>{plan.backup ? `${inr(plan.most)} at most, if the customer picks money` : opt.title}</small></span>{cmp.full > plan.most && <span className="save" style={{ alignSelf: 'center', textAlign: 'right' }}>Full refund<br />is {inr(cmp.full)}</span>}</div></section>}
    {opt !== cmp.pick && !no && <section className="learn"><p className="label">You picked a different option. Why?</p><Chips label="Why you changed it" value={claim.why} onChange={why => patch({ why })} items={WHY_CHANGED.map(x => [x, x])} /><p className="muted small">Optional. It helps later suggestions fit your shop.</p></section>}
    <section><div className="rowhead"><p className="label">Message to the customer</p>{!no && <div className="lang" role="group" aria-label="Message language">{[['hi', 'Hinglish'], ['en', 'English']].map(([k, v]) => <button key={k} aria-pressed={claim.lang === k} className={claim.lang === k ? 'on' : ''} onClick={() => { if (k !== claim.lang) say('lang', 'Merchant', `Switched the message to ${v}`); patch({ lang: k, text: null }); }}>{v}</button>)}</div>}</div>
      <textarea className="ta" aria-label="Message to the customer" rows={6} value={text} onChange={e => patch({ text: e.target.value })} />
      {!no && <div className="linkpill"><LinkIcon size="medium" color="surface.icon.primary.normal" />The customer’s claim link is added here</div>}
      <ul className="by"><li>{m.ai && !edited && <Spark />}{edited ? <span>You edited this. <button onClick={() => patch({ text: null })}>Undo my changes</button></span> : <span>{m.ai ? 'Written by AI. Change anything.' : 'Standard message. Change anything.'}</span>}</li>
        {(warn || !no) && <li className={warn ? 'warn' : ''} role={warn ? 'alert' : undefined}>{warn ? <InfoIcon size="small" color="feedback.icon.notice.intense" /> : <CheckIcon size="small" color="feedback.icon.positive.intense" />}<span>{warn || 'Checked by rules: the amounts match this plan'}</span></li>}</ul></section>
  </div><Foot><Btn disabled={!ok} onClick={approve}>{cta}</Btn>{!no && <button className="textbtn" onClick={skip}>Already agreed on WhatsApp? Skip the link</button>}<small>{no ? (claim.why ? 'You can reopen this claim later.' : 'Pick a reason first.') : 'Sent by SMS to the number used to pay.'}</small></Foot></>;
}

const Seal = ({ wait }) => <motion.div className={'seal ' + (wait ? 'wait' : '')} initial={{ scale: .5, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ type: 'spring', damping: 13, stiffness: 220 }}>
  <svg width="38" height="38" viewBox="0 0 24 24" fill="none" aria-hidden="true">{wait ? <><circle cx="12" cy="12" r="8.4" stroke="#8a5200" strokeWidth="2.4" /><path d="M12 7.4V12l3 2" stroke="#8a5200" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" /></> : <motion.path d="M5 12.5l4.5 4.5L19 7.5" stroke="#157a45" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" initial={{ pathLength: 0 }} animate={{ pathLength: 1 }} transition={{ delay: .28, duration: .45 }} />}</svg></motion.div>;

function Sent({ entry: e, setScreen, setToast }) {
  const no = e.state === 'refused', go = () => setScreen(no ? 'home' : 'buyer');
  useNext('sent', no ? 'Back to Home' : 'See what the customer gets', go);
  return <><div className="body done"><Seal wait={!no} /><h1>{no ? 'Claim refused' : 'Link sent to the customer'}</h1><p className="muted">{no ? 'The customer has your reason and can reply. You can reopen this from Claims.' : `You’ll get one notification when the customer picks${e.byTwo ? ', or at 2 pm if there’s no answer' : ''}. Nothing moves until you confirm.`}</p>
    <div className="stats two">{e.ms ? <div><b>{clock(e.ms)}</b><small>from sharing to {no ? 'refusing' : 'approving'}</small></div> : <div><b>{no ? 'Refused' : 'Approved'}</b><small>by the merchant</small></div>}<div><b>{inr(no ? 0 : e.most)}</b><small>{no ? 'cost today' : 'most it can cost'}</small></div></div>
  </div><Foot><Btn onClick={go}>{no ? 'Back to Home' : 'See what the customer gets'}</Btn>{!no && <button className="textbtn" onClick={() => setToast('Opens WhatsApp with the link ready')}>Send it on WhatsApp too</button>}</Foot></>;
}

/* ---------- Riya's phone: a web page, no app and no login ---------- */
const T = {
  hi: { sorry: 'Riya ji, humse galti hui. Kya theek rahega?', order: 'Aapka order', again: 'Fresh items, bilkul free', by: today => today ? 'Aaj shaam 7 baje tak aapke ghar' : 'Lagbhag 3 din mein', yes: today => today ? 'Haan, aaj bhej dijiye' : 'Haan, bhej dijiye', money: r => `${r} wapas`, days: '{i} ke paise. Aapke {v} par, 5 se 7 working days mein', take: r => `${r} wapas chahiye`, keep: 'Kuch wapas bhejne ki zaroorat nahi.', eat: 'Kharab ya leak hua khana please mat khaiye.', other: 'Dono theek nahi, mujhse baat kijiye', one: 'Yeh theek nahi, mujhse baat kijiye', ill: 'Kisi ki tabiyat kharab hai', more: 'Aur bhi items kharab hain', two: 'Dopahar 2 baje tak chuniye', safe: 'Yeh page kabhi OTP ya PIN nahi maangta.', all: 'poore order' },
  en: { sorry: 'Riya ji, we got this wrong. What would work for you?', order: 'Your order', again: 'Fresh items, free of cost', by: today => today ? 'At your door by 7 pm today' : 'In about 3 days', yes: today => today ? 'Yes, send them today' : 'Yes, send them', money: r => `${r} back`, days: 'For {i}. To your {v}, in 5 to 7 working days', take: r => `I’d like ${r} back`, keep: 'You don’t need to send anything back.', eat: 'Please don’t eat anything spoiled or leaking.', other: 'Neither works, please call me', one: 'This doesn’t work, please call me', ill: 'Someone feels unwell', more: 'More items are spoiled', two: 'Please choose by 2 pm', safe: 'This page never asks for an OTP or PIN.', all: 'the whole order' },
};
function Buyer({ entry: e, answer, set }) {
  const t = T[e.lang], order = ORDERS.find(o => o.id === e.order), fresh = e.opt.id === 'again', money = fresh ? e.backup : e.opt;
  useNext('buyer', fresh ? 'The customer picks fresh items' : `The customer picks ${inr(money.refund)} back`, () => answer(fresh ? e.opt : money));
  return <div className="buyer"><p className="whose">This is the customer’s phone now</p><div className="url"><LockIcon size="small" color="surface.icon.gray.muted" />claim link, opens in the browser</div><div className="in">
    <p className="muted">{SHOP} · {t.order} {inr(total(order))}</p><h1>{t.sorry}</h1>
    {fresh && <motion.div className="offer top" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}><div className="icons">{Object.keys(e.opt.send).map(k => <Thumb key={k} k={k} />)}</div><h2>{t.again}</h2><p>{itemsIn(e.opt.send, e.lang)}. {t.by(set.sameDay)}. {missingIn(e.opt, e.lang, inr)}</p>{e.byTwo && <p><b>{t.two}</b></p>}<Btn onClick={() => answer(e.opt)}>{t.yes(set.sameDay)}</Btn></motion.div>}
    <motion.div className={'offer ' + (fresh ? '' : 'top')} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: .1 }}><h2>{t.money(inr(money.refund))}</h2><p>{t.days.replace('{v}', order.via).replace('{i}', money.id === 'full' ? t.all : itemsIn(e.spoiled, e.lang))}</p><Btn sec={fresh} onClick={() => answer(money)}>{t.take(inr(money.refund))}</Btn></motion.div>
    <p className="warnline">{t.eat} {t.keep} {t.safe}</p>
    <div className="other-ways"><button className="textbtn red" onClick={() => answer('unwell')}>{t.ill}</button><button className="textbtn" onClick={() => answer('talk')}>{fresh ? t.other : t.one}</button>{money.id !== 'full' && <button className="textbtn" onClick={() => answer('more')}>{t.more}</button>}</div>
  </div></div>;
}

function Confirm({ entry: e, setScreen, confirm }) {
  const g = e.got, order = ORDERS.find(o => o.id === e.order), fresh = g.id === 'again', cta = fresh ? 'Confirm and book the courier' : `Send ${inr(g.refund)} to the customer`;
  useNext('confirm', cta, confirm);
  return <><Bar title="The customer picked" back={() => setScreen('home')} /><div className="body">
    <div className="sum"><span className="grow"><b>{fresh ? g.title : `${inr(g.refund)} back`}</b><small>{g.sub}</small></span><span className="cost"><b>{inr(g.cost)}</b><small>costs you</small></span></div>
    {fresh ? <section className="group" style={{ paddingBottom: 12 }}><p className="label">To pack{e.need ? ', by 4 pm today' : ''}</p>{Object.entries(g.send).map(([k, n]) => <div className="itemrow" key={k}><Thumb k={k} /><span className="grow"><b>{name(k, n)}</b>{k === BATCH.item && <small style={{ color: 'var(--amber)', fontWeight: 600 }}>Use the {BATCH.newer} batch. The {BATCH.date} one has {BATCH.claims + 1} complaints.</small>}</span></div>)}{g.refund > 0 && <div className="itemrow"><span className="icontile"><RupeeIcon size="large" color="surface.icon.primary.normal" /></span><span className="grow"><b>Refund {inr(g.refund)}</b><small>For {list(g.missing)}, to the customer’s {order.via}. It can’t be undone.</small></span></div>}
        <div className="itemrow"><span className="icontile" style={{ width: 42 }}><PackageIcon size="large" color="surface.icon.primary.normal" /></span><span className="grow"><b>Courier to the customer’s address</b><small>{order.far}. Same address as the order</small></span></div></section>
      : <Note tone="notice">It goes back to the customer’s original payment ({order.via}). A refund can’t be undone.</Note>}
    {fresh && g.send.pickle > 0 && g.send.sweet > 0 && <p className="sees"><Spark /><span>Pack the pickle in its own bag. In the photo, it leaked onto the sweets.</span></p>}
  </div><Foot><Btn onClick={confirm}>{cta}</Btn><small>{fresh ? 'This is your last tap for this claim.' : 'Check once more before you send it.'}</small></Foot></>;
}

function Done({ entry: e, log, setScreen, update }) {
  const now = rating(MONTH, log).score, was = rating(MONTH, log.filter(l => l !== e)).score, g = e.got, fresh = g.id === 'again', less = e.full - g.cost, line = g.id === e.opt.id ? e.line : e.backLine;
  useNext('done', 'See the home screen', () => setScreen('home'));
  return <><div className="body done"><Seal /><h1>{fresh ? 'Fresh ones are going to the customer' : `${inr(g.refund)} is on its way to the customer`}</h1><p className="muted">{fresh ? (e.need ? 'The courier is booked to arrive by 7 pm, before the puja.' : 'The courier is booked.') : 'The customer should see it in 5 to 7 working days.'}</p>
    <div className="stats two"><div><b>{inr(g.cost)}</b><small>cost you</small></div>{less > 0 ? <div><b style={{ color: 'var(--green)' }}>{inr(less)}</b><small>less than a full refund</small></div> : <div><b>Full</b><small>refund for the order</small></div>}</div>
    <button className="rateline" onClick={() => setScreen('rating')}><Ring n={now} /><span className="grow"><b>{now > was ? 'Your refund rating went up' : now < was ? 'Your refund rating went down' : 'Your refund rating'}</b><small>{was} to {now}. {e.fair === false ? 'The customer says it wasn’t fair, so this one scores 0.' : now < was ? 'You paid back more than what spoiled.' : `The customer ${e.fair ? 'says it was fair' : 'accepted'}, and you didn’t overpay.`}</small></span></button>
    <div className="watch"><p className="label">The customer has a say</p><p>Once it arrives, their link asks: <b>“Was this settled fairly?”</b> Try an answer:</p><div style={{ marginTop: 8 }}><Chips label="Customer’s answer, sample" value={e.fair === undefined ? null : e.fair ? 'yes' : 'no'} onChange={v => update({ fair: v === 'yes' })} items={[['yes', 'Yes, fair'], ['no', 'No']]} /></div></div>
    <div className="watch"><p className="label">What I’ll check next</p><p>{line ? <>I said: “{line.text}” </> : ''}In 60 days I’ll check if the customer has ordered again.</p></div>
    <div className="watch"><p className="label">What this could teach me</p><p>Example after 3 months, made-up numbers. Customers who ordered again:</p>{[['Fresh items', LEARN.fresh], ['Money back', LEARN.money]].map(([t, [a, b]]) => <div className="learnbar" key={t}><small>{t}</small><span><motion.i initial={{ width: 0 }} animate={{ width: `${a / b * 100}%` }} transition={{ delay: .3, duration: .7 }} /></span><b>{a} of {b}</b></div>)}<p className="past">I’d compare similar customers before changing what I suggest.</p></div>
  </div><Foot><Btn onClick={() => setScreen('home')}>Back to Home</Btn></Foot></>;
}

/* ---------- Safety: no costs, no AI wording ---------- */
function Safety({ S, story, flag, closeSafety, setScreen }) {
  useEffect(flag, []);
  const link = story === 'riya', [lang, setLang] = useState('hi'), text = link ? (lang === 'hi' ? 'Riya ji, jinki tabiyat kharab hai unhe please turant doctor ko dikhaiye, ya emergency ke liye 112 par call kijiye. Order ka khana bilkul mat khaiye, aur use sambhal ke rakhiye. Main aapko abhi call kar rahi hoon.' : 'Riya ji, please take whoever is unwell to a doctor right away, or call 112 in an emergency. Please don’t eat any food from the order, and keep it safely. I’m calling you now.') : SAFETY[lang](S.buyer);
  useNext('safety', 'Send this and call', closeSafety);
  return <><Bar title="Urgent" back={() => setScreen('home')} /><div className="body">
    <motion.div className="alarm" role="alert" initial={{ opacity: 0, scale: .97 }} animate={{ opacity: 1, scale: 1 }}><AlertTriangleIcon size="xlarge" color="feedback.icon.negative.intense" /><h2>{link ? 'Someone at the customer’s home feels unwell' : 'The customer’s daughter is unwell after eating the pickle'}</h2><p>This isn’t about money, so I’m not showing any costs. Call the customer first.</p></motion.div>
    {!link && <div className="said"><p className="label">The customer’s message</p><p className="quote">“{S.text}”</p><p className="muted small">{S.en}</p></div>}
    <section><div className="rowhead"><p className="label">Message to the customer</p><div className="lang" role="group" aria-label="Message language">{[['hi', 'Hinglish'], ['en', 'English']].map(([k, v]) => <button key={k} aria-pressed={lang === k} className={lang === k ? 'on' : ''} onClick={() => setLang(k)}>{v}</button>)}</div></div><div className="askbox">{text}</div><ul className="by"><li><LockIcon size="small" color="surface.icon.gray.muted" /><span>Fixed wording, not written by AI. I can’t judge if food is safe.</span></li></ul></section>
    <section className="next"><p className="label">When you tap</p><ul><li>This message goes to the customer, and your phone starts a call</li><li>The other {BATCH.made - BATCH.sold} jars from the {BATCH.date} batch are put on hold{link ? '. Ask what they ate, and hold the sweets too if needed' : ''}</li><li>The money waits. You can refund in full after the call</li></ul></section>
  </div><Foot><Btn red onClick={closeSafety}><PhoneIcon size="medium" color="surface.icon.staticWhite.normal" />Send this and call the customer</Btn></Foot></>;
}
function Safe({ S, setScreen, batch, warnOthers, order, say, update, entry, setToast }) {
  const o = ORDERS.find(x => x.id === S.order), [sure, setSure] = useState(false), warned = batch === 'warned', done = entry?.refunded;
  const cta = 'Warn the other customers', refund = () => { if (!sure) return setSure(true); say('refund', 'Merchant', `Refunded the customer ${inr(total(o))} in full`); update({ refunded: true }); };
  useNext('safe', warned ? 'See the home screen' : cta, warned ? () => setScreen('home') : warnOthers);
  return <><div className="body done"><Seal /><h1>The customer has your message</h1><p className="muted">Your phone is calling the customer now.</p>
    <div className="task"><span className="icontile stop"><Icon k="pickle" bad /></span><span><b>{BATCH.made - BATCH.sold} unsold jars are on hold</b><small>{BATCH.date} batch. Don’t sell or eat these.</small></span></div>
    <div className="watch"><p className="label">{warned ? 'Sent to everyone who bought it' : `${BATCH.sold} jars are already sold`}</p><p>“{OTHERS.hi(SHOP, BATCH.date)}”</p><p className="past" style={{ marginTop: 6 }}>{warned ? 'Fixed wording, sent by SMS.' : 'Fixed wording. It promises each customer a call about a refund, so be ready to make those calls.'}</p></div>
    <div className="watch"><p className="label">After the call</p>{done ? <p>The customer has been refunded {inr(total(o))} in full.</p> : <><p>I won’t suggest a cheaper choice for a health complaint.</p><button className="textbtn" style={{ textAlign: 'left', padding: '10px 0 0' }} onClick={refund}>{sure ? `Yes, refund ${inr(total(o))}. It can’t be undone` : `Refund the customer ${inr(total(o))} in full`}</button></>}</div>
  </div><Foot>{warned ? <Btn onClick={() => setScreen('home')}>Back to Home</Btn> : <><Btn red onClick={warnOthers}>{cta}</Btn><button className="textbtn" onClick={() => setScreen('home')}>Back to Home</button></>}</Foot></>;
}

const Tabs = ({ at, setScreen, setToast }) => <nav className="nav" aria-label="Main">{[['home', 'Home', HomeIcon], [null, 'Transactions', TransactionsIcon], ['claims', 'Claims', PackageIcon], ['settings', 'Account', UserIcon]].map(([k, t, I]) => <button key={t} aria-current={k && at === k ? 'page' : undefined} className={at === k ? 'on' : ''} onClick={() => k ? setScreen(k) : setToast('Not part of this prototype')}><I size="large" color={at === k ? 'surface.icon.primary.normal' : 'surface.icon.gray.muted'} />{t}</button>)}</nav>;
const Rs = ({ n }) => { const [a, b] = n.toFixed(2).split('.'); return <>₹{(+a).toLocaleString('en-IN')}<span className="dec">.{b}</span></>; };

function Home({ log, say, S, story, entry: e, setScreen, setToast, start, batch, setBatch, warnOthers }) {
  const incoming = !e, [ding, setDing] = useState(false), st = e?.state, closed = ['done', 'safety', 'refused'].includes(st), claims = BATCH.claims + 1, loud = closed && st !== 'refused' && batchAlert(claims, BATCH.sold, BATCH.usual), left = BATCH.made - BATCH.sold;
  const top = incoming || st === 'answered' || st === 'unwell' || st === 'talk' || st === 'more';
  useEffect(() => { if (st === 'done' && loud) say('batch', 'Rules', `Spoke up: ${claims} of ${BATCH.sold} jars from one batch had complaints`); }, []);
  useEffect(() => { if (!top) return setDing(false); const t = setTimeout(() => setDing(true), 600); return () => clearTimeout(t); }, [top]);
  const other = story === 'riya' ? 'kabir' : 'riya', go = { answered: 'confirm', unwell: 'safety', sent: 'buyer', talk: 'facts', more: 'facts' }[st], held = batch === 'hold' || batch === 'warned';
  const toChat = () => setScreen('chat'), rate = rating(MONTH, log);
  useNext('home', incoming ? 'Open the complaint' : st === 'answered' ? 'Open the customer’s choice' : st === 'unwell' ? 'Open the alert' : st === 'talk' || st === 'more' ? 'Update what went wrong' : st === 'sent' ? 'See what the customer gets' : loud && !batch ? `Hold the ${left} jars` : loud && batch === 'hold' ? 'Warn the other customers' : ENDS[other === 'kabir' ? 0 : 1], () => incoming ? toChat() : go ? setScreen(go) : loud && !batch ? hold() : loud && batch === 'hold' ? warnOthers() : start(other));
  const hold = () => { say('hold', 'Merchant', `Put ${left} jars on hold`); setBatch('hold'); };
  return <><div className="scroll home">
    <div className="hero"><div className="merchant"><span className="avatar">NS</span>{SHOP}</div><div className="cap">Collected today</div><div className="bigamt"><Rs n={14250} /></div><hr /><div className="cap">Next settlement</div><div className="mid"><Rs n={11830.5} /></div><div className="tiny">Arriving tomorrow</div></div>
    <div className="sheet0"><div className="tiles">{[[QRCodeIcon, 'QR', 'Codes'], [PaymentLinksIcon, 'Payment', 'Links'], [PaymentPagesIcon, 'Payment', 'Pages'], [MoreHorizontalIcon, 'More', 'Options']].map(([I, a, b]) => <button key={a + b} className="tile" onClick={() => setToast('Not part of this prototype')}><span><I size="xlarge" color="surface.icon.staticWhite.normal" /></span>{a}<br />{b}</button>)}</div>
      {st === 'sent' && <div className="nudge"><div className="row"><span className="icontile"><ClockIcon size="large" color="surface.icon.primary.normal" /></span><div><b>Waiting for the customer to pick</b><p>Nothing has moved. It can cost you {inr(e.most)} at most.</p></div></div><Btn small sec onClick={() => setScreen('buyer')}>See what the customer gets</Btn></div>}
      {st === 'answered' && <div className="nudge"><i className="dotp" /><div className="row"><span className="icontile"><CheckIcon size="large" color="surface.icon.primary.normal" /></span><div><b>The customer picked {e.got.id === 'again' ? 'fresh ones' : inr(e.got.refund) + ' back'}</b><p>One tap from you and it’s settled.</p></div></div><Btn small onClick={() => setScreen('confirm')}>Open the customer’s choice</Btn></div>}
      {(st === 'talk' || st === 'more') && <div className="nudge"><i className="dotp" /><div className="row"><span className="icontile"><PhoneIcon size="large" color="surface.icon.primary.normal" /></span><div><b>{st === 'talk' ? 'The customer wants you to call' : 'The customer says more items are spoiled'}</b><p>Nothing has moved. {st === 'talk' ? 'After the call, update' : 'Update'} what went wrong, and the choices change with it.</p></div></div><Btn small onClick={() => setScreen('facts')}>Update what went wrong</Btn></div>}
      {st === 'unwell' && <div className="nudge stop"><div className="row"><span className="icontile stop"><AlertTriangleIcon size="large" color="feedback.icon.negative.intense" /></span><div><b>Someone at the customer’s home feels unwell</b><p>{e.opt ? 'The plan is stopped. ' : ''}Call the customer first.</p></div></div><Btn small red onClick={() => setScreen('safety')}>Open the alert</Btn></div>}
      {loud && <div className={'nudge ' + (batch ? 'quiet' : 'tip')}>{!batch && <i className="dotp" />}<div className="row"><span className="icontile warn"><Icon k="pickle" bad /></span><div><b>{claims} complaints from one pickle batch</b><p>Packed {BATCH.date}. {claims} of the {BATCH.sold} jars sold so far, when about 1 would be usual.</p></div></div>
        {held ? <><Note tone="positive">{left} unsold jars are on hold.{batch === 'warned' ? ' Everyone who bought this batch has been warned.' : ''}</Note>{batch === 'hold' && <Btn small onClick={warnOthers}>Warn the other customers</Btn>}</> : batch === 'no' ? <Note tone="positive">Noted. I’ll stay quiet about this batch unless someone feels unwell.</Note> : <><p style={{ marginTop: 11 }}>Stopping the other {left} jars now could prevent more refunds.</p><div className="two"><Btn small onClick={hold}>Hold {left} jars</Btn><Btn small sec onClick={() => { say('hold', 'Merchant', 'Said it isn’t the batch'); setBatch('no'); }}>Not the batch</Btn></div></>}</div>}
      {(incoming || closed) && <button className="nudge quiet" onClick={() => setScreen('rating')}><div className="row"><Ring n={rate.score} /><div><b>Your refund rating</b><p>{rate.well} of {rate.all} complaints settled well this month. {incoming ? 'None waiting.' : 'See what would raise it.'}</p></div></div></button>}
      <div className="sec-h">Recent payments <small>December</small></div>{[ORDERS[1], ORDERS[0], ORDERS[2]].map(o => <div className="pay" key={o.id}><span className="grow"><b>{o.buyer}</b><small>{list(Object.fromEntries(Object.entries(o.lines).map(([k, l]) => [k, l.n])))}</small></span><span className="cost"><b>{inr(total(o))}</b><small>{o.paid}</small></span></div>)}
    </div></div><Tabs at="home" setScreen={setScreen} setToast={setToast} />
    <AnimatePresence>{ding && top && <motion.button className="ding" initial={{ y: -120 }} animate={{ y: 0 }} exit={{ y: -120 }} transition={{ type: 'spring', damping: 22, stiffness: 240 }} onClick={() => incoming ? toChat() : setScreen(go)}><span className="ava">{S.buyer[0]}</span><span className="grow"><small>{incoming ? 'WhatsApp, now' : 'Razorpay, now'}</small><b>{incoming ? `${S.buyer}, your customer` : st === 'answered' ? 'The customer has picked' : st === 'unwell' ? `Urgent: call the customer` : st === 'more' ? 'The customer found more spoiled items' : 'The customer wants a call'}</b><span>{incoming ? (S.kind === 'voice' ? 'Photo and a voice message' : S.text) : st === 'answered' ? 'Tap to confirm' : 'Tap to open'}</span></span></motion.button>}</AnimatePresence></>;
}

const Ring = ({ n, big }) => <span className={'ring100' + (big ? ' big' : '')} role="img" aria-label={`${n} out of 100`}><svg viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="19" /><motion.circle cx="22" cy="22" r="19" className="v" pathLength="100" initial={{ strokeDasharray: '0 100' }} animate={{ strokeDasharray: `${n} 100` }} transition={{ duration: .8, delay: .15 }} /></svg><b>{n}</b></span>;

/* ---------- Refund rating: the merchant's own score. It rates decisions, never customers ---------- */
function Rating({ log, setScreen, setToast }) {
  const r = rating(MONTH, log), row = (t, n) => <div className="rrow" key={t}><span className="grow">{t}</span><b>{n}</b></div>;
  useNext('rating', 'Back to Home', () => setScreen('home'));
  return <><Bar title="Refund rating" back={() => setScreen('home')} /><div className="body">
    <div className="rhead"><Ring n={r.score} big /><div><h2>{r.well} of {r.all} settled well</h2><p className="muted">{r.score >= r.last ? 'Up' : 'Down'} from {r.last} last month</p></div></div>
    <p className="sees"><InfoIcon size="medium" color="surface.icon.primary.normal" /><span><b>Each complaint scores 0 to 100.</b> Full points if the customer says it was fair and you didn’t overpay. The more you overpay, the fewer you get.</span></p>
    <div className="watch"><p className="label">What pulled it down</p>{row('You paid back more than what spoiled', r.over)}{row('You refused', r.refused)}{row('The customer said no, or not fair', r.no)}</div>
    <div className="watch up"><p className="label">What would raise it</p><p>Refund only what spoiled. This month, that alone could have made it <b>{r.could}</b>.</p></div>
    <div className="watch"><p className="label">What would stop complaints</p><p>Pickle is behind {r.pickle} of your {r.all} complaints. Pack it in its own bag.</p></div>
    <p className="past">Settled well means 80 points or more. Only you can see your score. Razorpay sees only the average across merchants. Refusing can’t raise it, and it never rates your customers. Health complaints aren’t scored. Sample numbers.</p>
  </div><Tabs at="home" setScreen={setScreen} setToast={setToast} /></>;
}

function Claims({ log, setScreen, setToast, start }) {
  useNext('claims', 'Back to Home', () => setScreen('home'));
  const state = { sent: ['a', 'Waiting for the customer'], answered: ['b', 'Needs your tap'], done: ['g', 'Settled'], refused: ['n', 'Refused'], talk: ['a', 'Wants a call'], more: ['a', 'More items spoiled'], unwell: ['a', 'Urgent'], safety: ['a', 'Batch on hold'] };
  return <><Bar title="Claims" /><div className="body">{log.length ? log.map(l => <div className="claimrow" key={l.story}><div className="rowhead"><b>{l.buyer}</b><span className={'pill ' + state[l.state][0]}>{state[l.state][1]}</span></div><p>{l.got ? l.got.title : l.opt ? l.opt.title : 'Health complaint'}</p>{l.opt && <small>{l.state === 'done' ? `Cost you ${inr(l.got.cost)}` : l.state === 'refused' ? `Reason: ${l.why.toLowerCase()}` : `Can cost ${inr(l.most)} at most. Nothing has moved.`}</small>}{l.opt && l.state !== 'refused' && <small>{l.changed ? `You changed the suggestion${l.why ? `: ${l.why.toLowerCase()}` : ''}` : 'You accepted the suggestion'}</small>}{l.state === 'refused' && <Btn small sec onClick={() => start(l.story)}>Reopen this claim</Btn>}</div>)
    : <div className="empty"><Icon k="sweet" size={56} /><h2>No claims yet</h2><p className="muted">When a customer sends a complaint on WhatsApp, select it, tap Share and pick Razorpay.</p></div>}</div><Tabs at="claims" setScreen={setScreen} setToast={setToast} /></>;
}

function Settings({ set, setSet, setScreen, setToast }) {
  useNext('settings', 'Back to Home', () => setScreen('home'));
  const num = (label, hint, val, on) => <label className="setrow"><span className="grow"><b>{label}</b>{hint && <small>{hint}</small>}</span><span className="num">₹<input inputMode="numeric" value={val} onChange={e => on(Math.min(9999, +e.target.value.replace(/\D/g, '') || 0))} /></span></label>;
  const tog = (label, hint, on, fn) => <div className="setrow"><span className="grow"><b>{label}</b><small>{hint}</small></span><Switch accessibilityLabel={label} isChecked={on} onChange={({ isChecked }) => fn(isChecked)} /></div>;
  const cost = k => v => setSet(s => ({ ...s, cost: { ...s.cost, [k]: v } })), stock = k => v => setSet(s => ({ ...s, stock: { ...s.stock, [k]: v } }));
  return <><Bar title="Claim settings" /><div className="body">
    <section className="group"><p className="label">What things cost you</p>{num('Box of kaju katli', 'Cost to make one', set.cost.sweet, cost('sweet'))}{num('Jar of mango pickle', 'Cost to make one', set.cost.pickle, cost('pickle'))}{num('Packing and courier', 'Same day, in your city', set.courier, v => setSet(s => ({ ...s, courier: v })))}</section>
    <section className="group"><p className="label">What you can do today</p>{tog('Same-day delivery', `Off means about ${set.slowDays} days`, set.sameDay, v => setSet(s => ({ ...s, sameDay: v })))}{tog('Kaju katli in stock', 'Off means it’s refunded instead', set.stock.sweet, stock('sweet'))}{tog('Mango pickle in stock', 'Off means it’s refunded instead', set.stock.pickle, stock('pickle'))}</section>
    <Note tone="positive">No money moves and nothing is packed without your tap. Refusing is never suggested.</Note>
    <p className="past">Concept prototype, not a Razorpay product. Sample data. The AI’s answers were saved in advance, the photo was made with AI, and the voice is a computer voice.</p>
  </div><Tabs at="settings" setScreen={setScreen} setToast={setToast} /></>;
}
