/* Everything couple-specific lives here; index.html reads it.
   Also update the hand-written <head> tags in index.html (title, description, og:*, twitter:*):
   link previews can't run this file.
   Times are the venue's local time. Keep the +07:00 offsets in step with `timezone`. */
const WEDDING = {
  names: ['John Doe', 'Jyoutee Shahi'],     // full names, shown on the hero
  short: ['John', 'Jo'],                    // what guests call them: "John & Jo", the "J&J" seal, calendar title. Omit to use first words
  blessing: '',                             // optional line above the names, e.g. '॥ शुभ विवाह ॥'. '' hides it
  parents: ['Mr & Mrs Doe', 'Mr & Mrs Shahi'],
  date: '2027-02-14T17:00:00+07:00',        // countdown target, hero date, calendar start
  endsAt: '2027-02-15T00:00:00+07:00',      // calendar end
  timezone: 'Asia/Bangkok',
  venue: {
    name: 'The Ivory Garden House',
    city: 'Bangkok',
    address: ['88 Sukhumvit Soi 49, Khlong Tan Nuea', 'Watthana, Bangkok 10110, Thailand'],
    mapQuery: 'Sukhumvit Soi 49, Bangkok',
    image: 'img/venue-neutral.webp',          // garden manor. img/venue.webp is the palace; a 16:9 photo of the real venue works too
  },
  arch: 'img/arch.webp',                    // hero frame: img/arch.webp (carved jharokha) or img/arch-neutral.webp (simple gold arch)
  story: 'Two hearts, two families, one beautiful beginning. Join us as we begin our forever, surrounded by the people we love most.',
  eventsTitle: 'A weekend to remember',
  // Each event: name, start (venue time), text, and optionally:
  //   icon  - a watercolor icon. Without one, the time shows large instead.
  //           Neutral: img/ceremony.webp (rings), img/ceremony-arch.webp (floral arch), img/reception.webp (champagne),
  //                    img/dinner.webp, img/music.webp (gramophone), img/cake.webp, img/brunch.webp, img/party.webp (lanterns)
  //           Indian:  img/haldi.webp, img/mehendi.webp, img/sangeet.webp, img/wedding.webp (mandap)
  // Add, remove or reorder freely; the timeline and calendar follow this list.
  events: [
    { name: 'Welcome Dinner',  start: '2027-02-13T19:00:00+07:00', icon: 'img/dinner.webp',    text: 'An easy first evening to arrive, catch up and meet both families.' },
    { name: 'Music Night',     start: '2027-02-13T21:00:00+07:00', icon: 'img/music.webp',     text: 'Songs, dancing and a few surprise performances.' },
    { name: 'Ceremony',        start: '2027-02-14T17:00:00+07:00', icon: 'img/ceremony.webp',  text: 'Where we make it official, with a few happy tears.' },
    { name: 'Reception',       start: '2027-02-14T20:00:00+07:00', icon: 'img/reception.webp', text: 'Dinner, toasts and dancing till late.' },
    { name: 'Farewell Brunch', start: '2027-02-15T11:00:00+07:00', icon: 'img/brunch.webp',    text: 'Coffee, pastries and one last goodbye before everyone heads home.' },
  ],
  dressCode: {
    title: 'Formal & festive',
    colors: ['#f7ecd8', '#eab9a3', '#e3c47e', '#c49a6c', '#8e6a4a'],
    note: 'Dress up, wear colour and be comfortable enough to dance. Ivory, blush and gold will look lovely in the photographs.',
  },
  rsvpBy: '2027-01-31',
  hashtag: '#JohnWedsJo',
  footerNote: 'Sample invitation · names and venue are placeholders', // '' hides it
};
