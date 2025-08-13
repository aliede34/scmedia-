// Minimal client-side JS placeholder
(function () {
  var btn = document.getElementById('mobileMenuButton');
  if (!btn) return;
  var menu = document.getElementById('mobileMenu');
  var desktopMenu = document.getElementById('desktopMenu');
  btn.addEventListener('click', function () {
    if (!menu) return;
    var isHidden = menu.classList.contains('hidden');
    if (isHidden) menu.classList.remove('hidden'); else menu.classList.add('hidden');
  });
  // Ensure menu closes when resizing to desktop
  window.addEventListener('resize', function(){
    if (window.innerWidth >= 768 && menu && !menu.classList.contains('hidden')) {
      menu.classList.add('hidden');
    }
  });
})();

