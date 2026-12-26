// Room geometry: x right, y forward, z up, metres. The player's eye is at (0,0,1.6).
const GUESTS = {
  hale: { n: 'Dr Ambrose Hale', r: 'the family doctor', m: 1 }, finch: { n: 'Clara Finch', r: 'the paid companion', m: 0 }, rourke: { n: 'Captain Silas Rourke', r: 'an old friend of the late husband', m: 1 },
  marsh: { n: 'Lady Odette Marsh', r: 'the rival', m: 0 }, pike: { n: 'Jonah Pike', r: 'the groundskeeper', m: 1 }
};
const CASES = [
  { id: 'hall', name: 'The Clock That Lies', place: 'The hall', par: 240, intro: 'The front door locks itself behind you. In the hall, a clock is still running. Nobody has wound it for a hundred years.' },
  { id: 'study', name: 'Three Numbers', place: 'The study', par: 300, intro: 'Eleanor Vesper kept one secret in a safe. Someone tried to guess the numbers. They wrote down how close they came.' },
  { id: 'dining', name: 'Who Poured the Wine', place: 'The dining room', par: 300, intro: 'The table is still laid for six. Five faces look down from the wall. One of them poisoned her, and they are ready to talk.' },
  { id: 'bath', name: 'The Weight of Water', place: 'The washroom', par: 260, intro: 'After dinner somebody washed their hands here for a very long time. The key is under the black water, and the drain only opens for the right weight.' },
  { id: 'cellar', name: 'The Sixth Chair', place: 'The cellar', par: 280, intro: 'Below the house there are six chairs in a circle. Five are taken.' }
];
// Render data: layer brightness, ghost image areas, ghost positions
const ROOM = {"hall": {"sc": [0.4166, 0.0766, 0.1163], "g": [[0.296875, 0.359375, 0.3515625, 0.546875], [0.3046875, 0.4921875, 0.2109375, 0.609375]], "gs": [[0.1312, 0.6494, 0.044], [0.1027, 0.1051, 0.0691]], "gp": [[-3.25, 1.72, 1.35], [-0.95, 1.3, 1.35]]}, "study": {"sc": [0.4099, 0.0519, 0.0615], "g": [[0.3828125, 0.453125, 0.34375, 0.546875], [0.2734375, 0.484375, 0.1875, 0.625]], "gs": [[0.1189, 0.267, 0.0655], [0.1329, 0.1016, 0.099]], "gp": [[-1.75, 3.0, 1.35], [-1.0, 1.05, 1.35]]}, "dining": {"sc": [0.4351, 0.1039, 0.032], "g": [[0.4765625, 0.5234375, 0.3984375, 0.53125], [0.265625, 0.4453125, 0.2109375, 0.609375]], "gs": [[0.2371, 6.3059, 0.032], [0.0894, 0.2671, 0.05]], "gp": [[0, 5.6, 1.35], [-1.3, 1.0, 1.35]]}, "bath": {"sc": [0.2621, 0.0789, 0.0365], "g": [[0.3359375, 0.4609375, 0.28125, 0.6328125], [0.359375, 0.578125, 0.1796875, 0.6328125]], "gs": [[0.1051, 0.0479, 0.1106], [0.0728, 0.0567, 0.095]], "gp": [[-1.2, 1.62, 1.6300000000000001], [-0.25, 1.35, 1.35]]}, "cellar": {"sc": [0.4246, 0.0935, 0.1698], "g": [[0.4765625, 0.53125, 0.3828125, 0.53125], [0.3046875, 0.515625, 0.1796875, 0.6328125]], "gs": [[0.072, 0.1755, 0.0197], [0.0882, 0.17, 0.054]], "gp": [[0.12, 4.7, 1.35], [-0.75, 1.2, 1.35]]}};
