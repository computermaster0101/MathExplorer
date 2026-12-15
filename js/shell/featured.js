// Featured discoveries (shown under the explorer cards in the gallery, js/shell/gallery.js): hand-picked views, each a plain
// link whose view code restores the exact state. The codes are the explorers' own readable view codes (fractal/io/share.js,
// knot/index.js, attractor/index.js); settings left out take their defaults. Pictures are the site's own explorer pictures.
export const FEATURED = [
  { explorer: 'fractal', title: 'Seahorse Valley', code: 'v=11&m=explore&t=mandelbrot&x=-0.7436447860&y=0.1318252536&sc=0.003&pal=aurora',
    text: 'Zoom into the Mandelbrot set\'s famous valley: spirals of seahorse tails, each made of smaller copies of the whole set.', alt: 'A spiral of seahorse-tail shapes in the Mandelbrot set, in aurora colours' },
  { explorer: 'fractal', title: 'Elephant Valley', code: 'v=11&m=explore&t=mandelbrot&x=0.2850&y=0.0110&sc=0.012&pal=aurora',
    text: 'The other side of the cardioid, where curling trunks of the set reach out in pairs.', alt: 'Curling elephant-trunk shapes at the edge of the Mandelbrot set' },
  { explorer: 'fractal', title: 'The double spiral', code: 'v=11&m=explore&t=mandelbrot&x=-0.761574&y=-0.0847596&sc=0.002&pal=aurora',
    text: 'Two arms wind round each other in a spiral that never ends: the same twist repeats at every depth.', alt: 'Two interlocking spiral arms in the Mandelbrot set' },
  { explorer: 'fractal', title: 'A little ship in the Burning Ship', code: 'v=11&m=explore&t=burning-ship&x=-1.7615&y=0.028&sc=0.045&pal=aurora',
    text: 'Take the absolute value inside the Mandelbrot formula and you get a burning ship; a small copy of it sails on the far spike.', alt: 'A small ship-shaped copy of the Burning Ship fractal' },
  { explorer: 'knot', title: 'The (5, 3) torus knot', code: 's=torusknot&kp=5&kq=3',
    text: 'One loop winding five times round a doughnut\'s hole and three times through it: a knot that can\'t be undone.', alt: 'A glossy tube winding five times round a doughnut shape' },
  { explorer: 'attractor', title: 'The Lorenz butterfly', code: 's=lorenz&m=path',
    text: 'A weather model with three equations. It never repeats and never settles, and the path draws a butterfly.', alt: 'A glowing double-winged curve, the Lorenz attractor' },
  { explorer: 'attractor', title: 'Rössler\'s ribbon', code: 's=rossler&m=path',
    text: 'The simplest chaos: a ribbon that spirals out, folds over and returns, never taking the same path twice.', alt: 'A looping ribbon curve, the Rössler attractor' },
];
