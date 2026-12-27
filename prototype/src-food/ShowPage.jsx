import React, { useEffect, useRef, useState } from 'react';
import { motion, useReducedMotion } from 'framer-motion';

const inr = n => '₹' + n.toLocaleString('en-IN');
// One idea per step: title, then at most 25 words. The phone does the rest.
const STEPS = {
  riya: [
    ['A customer’s order arrived partly spoiled', '4 of 6 items, from a ₹1,800 order. The customer wants a refund. Should the merchant refund it all, or argue and maybe lose the customer?'],
    ['The customer asks for money, but needs sweets', 'AI reads the customer’s photo and voice note, and finds one more thing: there’s a puja tomorrow.'],
    ['Refusing looks free. It may not be.', 'It could lose a customer who has spent ₹9,400. Fresh items cost the merchant ₹740 and can still arrive today.'],
    ['One plan, one link', 'The merchant approves the plan. The customer picks fresh items or ₹1,200 back, with no app and no login.'],
    ['₹740, not ₹1,800', 'Sweets can arrive before the puja, and the merchant’s refund rating goes up. Atticus also spots a bad pickle batch.'],
  ],
  kabir: [
    ['Another customer’s daughter is ill', 'The customer writes that she is vomiting after eating the pickle.'],
    ['So the costs disappear', 'No prices and no choices. The merchant gets a fixed safety message and one job: call the customer.'],
    ['Then everyone else is warned', 'The 80 unsold jars go on hold. The merchant can warn whoever bought the 40 already sold.'],
  ],
};
// The phone has six stages for Riya. Approving and picking on the link are one step here.
const SHOWN = { riya: [0, 1, 2, 3, 3, 4], kabir: [0, 1, 2] }, JUMP = { riya: [0, 1, 2, 3, 5], kabir: [0, 1, 2] };

const TABS = [['riya', 'Spoiled order'], ['kabir', 'Someone is ill']];
const Tick = () => <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#1f8a5b" /><path d="M7 12.5l3.4 3.4L17 9" stroke="#fff" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>;

export default function ShowPage() {
  const calm = useReducedMotion(), frame = useRef(null), [at, setAt] = useState({ i: 0, story: 'riya', next: null });
  const fit = () => { const w = innerWidth, room = innerHeight - 84, h = Math.min(844, Math.max(764, room)); return { h, k: Math.min(1, w > 900 ? room / h : (w - 32) / 414) }; }, [size, setSize] = useState(fit);
  useEffect(() => { const f = () => setSize(fit()); addEventListener('resize', f); return () => removeEventListener('resize', f); }, []);
  useEffect(() => { const f = e => { if (e.source === frame.current?.contentWindow && e.data?.at) setAt(o => ({ ...e.data.at, i: e.data.at.i ?? o.i })); }; addEventListener('message', f); return () => removeEventListener('message', f); }, []);
  const say = m => frame.current.contentWindow.postMessage(m, '*'), { story } = at, steps = STEPS[story], k = SHOWN[story][at.i] ?? steps.length - 1, cost = at.stats?.cost;
  // The card follows what was really chosen on the phone, so it never claims the wrong thing.
  const st = at.stats?.st, pick = at.stats?.pick, usual = cost == null || (pick === 'again' && cost === 740);
  const other = story !== 'riya' ? null
    : ['unwell', 'safety'].includes(st) ? ['Someone is ill, so the costs disappear', 'The plan stops. The merchant gets a fixed safety message and one job: call the customer.']
    : st === 'talk' ? ['The customer wants a call', 'No money has moved. After the call, the merchant updates what went wrong and compares again.']
    : st === 'more' ? ['The customer reports more spoiled items', 'No money has moved. The merchant updates the count, and Atticus compares the choices again.']
    : k === 4 && cost != null && cost !== 740 ? [`Settled for ${inr(cost)}`, 'The customer gets their choice. Atticus also spots a bad pickle batch, so the merchant can stop the next complaint.']
    : k === 3 && (pick === 'refuse' || st === 'refused') ? ['The merchant can still refuse', 'Atticus shows the risk first and asks for a reason. No money moves.']
    : k === 3 && !usual ? ['One plan, one link', 'The merchant approves the plan. The customer replies on the link, with no app and no login.']
    : k === 2 && !usual ? ['Each choice has a cost and a risk', 'Tap a choice to see what could happen next. The merchant decides.'] : null, [title, body] = other || steps[k], blocked = at.next?.startsWith('!');
  // A story ends on its own card. Nothing new starts until the next one is chosen.
  const no = story === 'riya' ? 1 : 2, end = !!at.end, [done, setDone] = useState({}), s = at.stats || {};
  useEffect(() => { if (end || k === 0) setDone(d => ({ ...d, [story]: end })); }, [end, k, story]);
  const both = end && done.riya && done.kabir, go = id => say({ go: id });
  const [endTitle, endBody] = story === 'kabir' ? ['The customer was called first', 'No prices were shown. The 80 unsold jars are on hold, and the other customers are warned.']
    : st === 'safety' ? ['The customer was called first', 'Someone was ill, so the plan stopped. No money has moved.']
    : st === 'refused' ? ['The claim was refused', 'No money moved. The merchant saw the risk before deciding.']
    : [`Settled for ${inr(cost ?? 0)}${s.full > cost ? `, not ${inr(s.full)}` : ''}`, usual && s.need === 'Puja tomorrow' ? 'The customer gets fresh sweets before the puja. The merchant keeps more money, and maybe the customer.' : 'The customer got what they picked, and the merchant gave the last tap.'];
  return <>
    <header className="pg-top"><svg width="28" height="28" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="13" fill="#16213a" /><path d="M13 36 L24 13" stroke="#5b93ff" strokeWidth="7" strokeLinecap="round" /><path d="M35 36 L24 13" stroke="#ff9a56" strokeWidth="7" strokeLinecap="round" /><circle cx="24" cy="31" r="3.6" fill="#fff" /></svg><b>Atticus</b><span><strong>By Aasaf Khan, BITS Pilani.</strong> Concept prototype, not a Razorpay product. Sample data. AI answers are saved in advance.</span></header>
    <main className="pg">
      <div className="pg-left">
        <h1>When an order goes wrong, small merchants lose money or a customer. <em>Atticus helps them lose less.</em></h1>
        <div className="pg-tabs" role="group" aria-label="Two stories">{TABS.map(([id, t], n) => <button key={id} aria-pressed={id === story} className={id === story ? 'on' : ''} onClick={() => go(id)}>{done[id] && <Tick />}<span><small>Story {n + 1}</small> {t}</span></button>)}</div>
        <section className={'pg-card' + (end ? ' end' : '')} aria-label="Guided demo">
          <div className="pg-dots">{steps.map(([t], n) => <button key={t} aria-label={`Step ${n + 1}: ${t}`} aria-current={n === k ? 'step' : undefined} className={n <= k ? 'on' : ''} onClick={() => say({ jump: JUMP[story][n] })} />)}<small>{end ? 'Done' : `Step ${k + 1} of ${steps.length}`}</small></div>
          <motion.div key={story + k + (end ? 'end' : title)} aria-live="polite" initial={calm ? false : { opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .25 }}>{end ? <><div className="pg-fin"><Tick />{both ? 'Both stories finished' : `Story ${no} finished`}</div><h2>{endTitle}</h2><p>{endBody}</p></> : <><h2>{title}</h2><p>{body}</p></>}</motion.div>
          {end ? <div className="pg-nav"><button className="sw-btn line" onClick={() => go(story)}>Replay story {no}</button><button className="sw-btn blue" onClick={() => go(no === 1 ? 'kabir' : 'riya')}>{no === 1 ? 'Start story 2: Someone is ill' : 'Go to story 1: Spoiled order'}</button></div> : <div className="pg-nav"><button className="sw-btn line" disabled={k === 0} onClick={() => say({ jump: JUMP[story][k - 1] })}>Back</button><button className="sw-btn blue" disabled={!at.next || blocked} onClick={() => say({ next: true })}>{blocked ? at.next.slice(1) : at.next || 'One moment…'}</button></div>}
        </section>
        <p className="pg-how">A customer complains. Atticus shows the <b>merchant</b> the best way to settle it.</p>
        <p className="pg-more">For any small online merchant. This demo uses food.</p>
      </div>
      <div className="pg-phone" style={{ '--h': size.h + 'px', '--k': size.k }}><div className="phone"><iframe ref={frame} title="Phone prototype" src={location.href.split('#')[0] + '#app'} allow="autoplay" /></div>{end && <div className="pg-endbar" role="status"><b><Tick />Story {no} finished</b><button onClick={() => { go(no === 1 ? 'kabir' : 'riya'); scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' }); }}>{no === 1 ? 'Start story 2' : 'Go to story 1'}</button></div>}</div>
    </main></>;
}
