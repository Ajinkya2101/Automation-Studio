// Dark mode, chosen in the user menu and kept per browser. Loaded in <head>, before the page
// paints, so a dark page never flashes white. 'midnight' is the earlier name of the same setting.
try {
  const v = localStorage.getItem('studio.theme');
  if (v === 'dark' || v === 'midnight') document.documentElement.dataset.theme = 'dark';
} catch (e) { /* storage blocked: stay light */ }
