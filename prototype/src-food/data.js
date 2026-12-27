// Sample data only. People, orders, prices and the AI's answers are made up or saved in advance.
export const SHOP = "Nisha's Sweets";
export const LIMIT = 10; // claims accepted this many days after payment

export const ITEMS = {
  sweet: { one: 'box of kaju katli', many: 'boxes of kaju katli', short: ['sweet box', 'sweet boxes'] },
  pickle: { one: 'jar of mango pickle', many: 'jars of mango pickle', short: ['pickle jar', 'pickle jars'] },
};
export const DEFAULTS = {
  cost: { sweet: 150, pickle: 140 }, // what it costs Nisha to make one
  courier: 150,                      // packing and a same-day courier in her own city
  sameDay: true,                     // can a parcel sent now arrive today?
  slowDays: 3,                       // otherwise it takes this many days
  stock: { sweet: true, pickle: true },
};
export const ORDERS = [
  { id: 'riya', no: 4821, buyer: 'Riya', lines: { sweet: { n: 5, price: 300 }, pickle: { n: 1, price: 300 } }, paid: '22 Dec', days: 4, via: 'UPI', far: 'Same city, 9 km', past: { orders: 6, spent: 9400 } },
  { id: 'kabir', no: 4836, buyer: 'Kabir', lines: { pickle: { n: 2, price: 300 } }, paid: '23 Dec', days: 3, via: 'card', past: { orders: 0, spent: 0 } },
  { id: 'meera', no: 4829, buyer: 'Meera', lines: { sweet: { n: 2, price: 300 } }, paid: '22 Dec', days: 4, via: 'UPI', past: { orders: 1, spent: 600 } },
];
// One day's pickle. Riya's or Kabir's complaint is added to these on top.
export const BATCH = { item: 'pickle', date: '18 Dec', made: 120, sold: 40, claims: 5, usual: .025, newer: '24 Dec' };
// Made-up results to show what learning would look like after three months.
export const LEARN = { fresh: [14, 18], money: [9, 20] };

// The shop's month so far, before this demo's complaint. Made up.
export const MONTH = { all: 22, points: 1700, well: 17, over: 3, overLost: 300, refused: 1, no: 1, pickle: 8, last: 71 };

export const STORIES = {
  riya: {
    buyer: 'Riya', order: 'riya', kind: 'voice',
    text: 'Namaste Nisha ji, teen mithai ke dabbe aur achaar, sab kharab aaye hain. Kal ghar pe puja hai. Please mere paise wapas kar dijiye.',
    en: 'Hello Nisha, three sweet boxes and the pickle all arrived spoiled. There’s a puja at home tomorrow. Please refund me.',
    photo: { spoiled: { sweet: 2, pickle: 1 }, sees: 'Two crushed sweet boxes with oil on them, and a pickle jar with a loose lid.' },
    says: { sweet: 3, pickle: 1 }, wants: 'money', need: 'puja',
    needText: 'Sweets in time for tomorrow’s puja',
  },
  kabir: {
    buyer: 'Kabir', order: 'kabir', kind: 'text',
    text: 'Achaar ka taste ajeeb tha, khatta sa. Khane ke baad se beti ko ulti ho rahi hai. Kya karun?',
    en: 'The pickle tasted odd, sort of sour. My daughter has been vomiting since she ate it. What should I do?',
    photo: null, says: { pickle: 1 }, wants: 'unsure', need: null, unwell: true,
  },
};
export const PEAKS = [0.88,0.86,0.38,0.85,0.32,0.53,0.43,0.08,0.08,0.65,1.0,0.81,0.16,0.61,0.3,0.54,0.43,0.71,0.21,0.57,0.27,0.38,0.36,0.08,0.08,0.66,0.33,0.56,0.52,0.17,0.56,0.46,0.36,0.57,0.19,0.46,0.51,0.28,0.5,0.41,0.27,0.08,0.69,0.43,0.75,0.44,0.51,0.48,0.38,0.28,0.35,0.47,0.24,0.39,0.34,0.1];
export const VOICE_LEN = 8.47;
