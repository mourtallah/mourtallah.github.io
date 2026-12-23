export interface Reel {
  id: string;
  code: string;
  label: string;
  era: 'current' | 'archive-2024';
  video: string;
  poster: string;
  gif: string;
  alt: string;
}

export const REELS: Reel[] = [
  {
    id: 'bladerunner',
    code: '01',
    label: '2049 NEON',
    era: 'current',
    video: '/media/reel-bladerunner.mp4',
    poster: '/media/reel-bladerunner.jpg',
    gif: '/images/mood/current/bladerunner.gif',
    alt: 'Blade Runner 2049 neon bridge atmosphere',
  },
  {
    id: 'neotokyo-rain',
    code: '02',
    label: 'NEO-TOKYO',
    era: 'current',
    video: '/media/reel-neotokyo-rain.mp4',
    poster: '/media/reel-neotokyo-rain.jpg',
    gif: '/images/mood/current/neotokyo-rain.gif',
    alt: 'Rainy cyberpunk rooftop at night',
  },
  {
    id: 'akira',
    code: '03',
    label: 'KANEDA',
    era: 'current',
    video: '/media/reel-akira.mp4',
    poster: '/media/reel-akira.jpg',
    gif: '/images/mood/current/akira.gif',
    alt: 'Akira red goggles anime loop',
  },
  {
    id: 'video-store',
    code: '04',
    label: 'MIDNIGHT VHS',
    era: 'current',
    video: '/media/reel-video-store.mp4',
    poster: '/media/reel-video-store.jpg',
    gif: '/images/mood/current/video-store.gif',
    alt: 'Rainy neon video store at night',
  },
  {
    id: 'bebop',
    code: '05',
    label: 'SPIKE NOIR',
    era: 'current',
    video: '/media/reel-bebop.mp4',
    poster: '/media/reel-bebop.jpg',
    gif: '/images/mood/current/bebop.gif',
    alt: 'Cowboy Bebop Spike Spiegel noir scene',
  },
  {
    id: 'cinema-2024',
    code: '06',
    label: 'ANAMORPHIC',
    era: 'archive-2024',
    video: '/media/reel-01-cinema.mp4',
    poster: '/media/reel-01-cinema.jpg',
    gif: '/images/mood/mood-1.gif',
    alt: 'Archived 2024 widescreen cinema loop',
  },
  {
    id: 'noir-2024',
    code: '07',
    label: 'CRIMSON NOIR',
    era: 'archive-2024',
    video: '/media/reel-02-noir.mp4',
    poster: '/media/reel-02-noir.jpg',
    gif: '/images/mood/mood-3.gif',
    alt: 'Archived 2024 monochrome crimson anime loop',
  },
  {
    id: 'arcade-2024',
    code: '08',
    label: 'INSERT COIN',
    era: 'archive-2024',
    video: '/media/reel-03-arcade.mp4',
    poster: '/media/reel-03-arcade.jpg',
    gif: '/images/mood/mood-5.gif',
    alt: 'Archived 2024 arcade handshake loop',
  },
];

export const ARCHIVE_STILLS_2024 = [
  {
    src: '/images/mood/mood-6.png',
    alt: 'Archived 2024 mood board still 1',
  },
  {
    src: '/images/mood/mood-4.jpg',
    alt: 'Archived 2024 mood board still 2',
  },
];
