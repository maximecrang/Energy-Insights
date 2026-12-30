/* Comparateur d'images et sommaire actif. */
for (const c of document.querySelectorAll(".comparateur"))
  c.querySelector("input").addEventListener("input", e => c.style.setProperty("--x", e.target.value + "%"));

const liens = new Map([...document.querySelectorAll(".sommaire a")].map(a => [a.hash.slice(1), a]));
const titres = [...liens.keys()].map(id => document.getElementById(decodeURIComponent(id)));
function suivre() {
  const courant = titres.filter(t => t.getBoundingClientRect().top < 140).pop();
  for (const [id, a] of liens) a.classList.toggle("actif", !!courant && id === courant.id);
}
addEventListener("scroll", suivre, { passive: true });
suivre();
