// Midnight mode, chosen in the user menu and kept per browser. Loaded in <head>, before the page
// paints, so a midnight page never flashes white.
try {
  if (localStorage.getItem('studio.theme') === 'midnight') document.documentElement.dataset.theme = 'midnight';
} catch (e) { /* storage blocked: stay light */ }
