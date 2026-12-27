import React, { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import WaveSurfer from 'wavesurfer.js';
import { PEAKS, VOICE_LEN } from './data.js';
import voice from './assets/riya3.mp3?inline';
import parcel from './assets/parcel.jpg?inline';

/* Riya's photo, AI-generated for the demo: two crushed, oily sweet boxes and a leaking pickle jar. Always shown with its label. */
const RINGS = [{ x: 7, y: 20, w: 43, h: 29 }, { x: 6, y: 48, w: 45, h: 30 }, { x: 60, y: 27, w: 33, h: 39 }];
export const Shot = ({ rings = true, tag = true }) => <><img className="photo" src={parcel} alt="Open parcel with two crushed, oil-stained sweet boxes and a leaking pickle jar" draggable="false" />{rings && RINGS.map((r, i) => <motion.span key={i} className="ring" aria-hidden="true" style={{ left: r.x + '%', top: r.y + '%', width: r.w + '%', height: r.h + '%' }} initial={{ opacity: 0, scale: 1.6 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: .4 + i * .18, duration: .45, ease: [.2, .8, .2, 1] }} />)}{tag && <span className="drawn">AI-generated sample</span>}</>;

export function Voice({ tone = '#1161F2', rest = '#B9C3CC' }) {
  const box = useRef(null), ws = useRef(null), [on, setOn] = useState(false), [t, setT] = useState(0);
  useEffect(() => {
    const w = ws.current = WaveSurfer.create({ container: box.current, height: 30, barWidth: 3, barGap: 2, barRadius: 3, cursorWidth: 0, interact: false, waveColor: rest, progressColor: tone, url: voice, peaks: [PEAKS], duration: VOICE_LEN });
    w.on('play', () => setOn(true)); w.on('pause', () => setOn(false)); w.on('finish', () => { setOn(false); w.setTime(0); setT(0); }); w.on('timeupdate', setT); w.on('error', () => setOn(false));
    return () => w.destroy();
  }, []);
  return <div className="voice">
    <button aria-label={on ? 'Pause voice note' : 'Play voice note'} style={{ background: tone }} onKeyDown={e => e.stopPropagation()} onClick={e => { e.stopPropagation(); ws.current.playPause().catch?.(() => {}); }}>
      <svg width="14" height="14" viewBox="0 0 14 14" fill="#fff">{on ? <path d="M2 1h3.4v12H2zM8.6 1H12v12H8.6z" /> : <path d="M3 .8v12.4L13 7z" />}</svg></button>
    <div className="wave" ref={box} /><span>0:{String(Math.round(on || t ? t : VOICE_LEN)).padStart(2, '0')}</span></div>;
}

export const Icon = ({ k, size = 24, bad }) => k === 'pickle'
  ? <svg width={size} height={size} viewBox="0 0 26 26" fill="none" aria-hidden="true"><path d="M7 9h12a2 2 0 0 1 2 2v9a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3v-9a2 2 0 0 1 2-2z" fill="currentColor" opacity=".18" /><path d="M7 9h12a2 2 0 0 1 2 2v9a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3v-9a2 2 0 0 1 2-2z" stroke="currentColor" strokeWidth="1.6" /><path d={bad ? 'M7 6.5 19 3.6M21 12c2 2 1 6 2 9' : 'M7 5.5h12'} stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" /></svg>
  : <svg width={size} height={size} viewBox="0 0 26 26" fill="none" aria-hidden="true"><path d={bad ? 'M3 9l9 1.6L23 8v11l-10 2.4L3 19z' : 'M3 8h20v12H3z'} fill="currentColor" opacity=".18" /><path d={bad ? 'M3 9l9 1.6L23 8v11l-10 2.4L3 19zM12 10.6l-1.6 4 2.8 2-1.2 4.4' : 'M3 8h20v12H3zM3 12h20M13 8v12'} stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" strokeLinecap="round" /></svg>;
