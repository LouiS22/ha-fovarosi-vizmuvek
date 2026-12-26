/**
 * A Home Assistant felülete induláskor lecseréli a böngésző customElements
 * regiszterét. Ami előbb regisztrál, azt a felület később nem találja meg
 * („Custom element doesn't exist”), ezért a kártyákkal megvárjuk az indulását.
 */
customElements.whenDefined("home-assistant").then(() =>
  import(`./vizmuvek-cards.js${new URL(import.meta.url).search}`));
