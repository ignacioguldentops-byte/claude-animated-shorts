# El cesto (Chelsea-Bayern, April 2005) — work in progress

Hook (user rule 2026-11-30: name the absurd cause, keep the why for later): "A Mourinho casi lo mata un cesto de ropa
sucia."

Story type: the cochinillo model (user's verdict 2026-12-02: "Me encanta"): an everyday place (the kit man's laundry), a
named everyman (Stuart, the kit man), a famous football name, a humble object (a laundry basket), told with realistic 3D
sets and doodle characters.

Look: Blender (`bpy`) Cycles sets (`blender/lav.py` laundry, `vest.py` dressing room, `pas.py` corridor, `dentro.py`
inside the basket) with the doodle cards on top. The wheeled wicker basket is a real 3D prop (`kit.basket`) that the
staging moves through `props` (`bshow, bx, by, byaw, blid, broll, bz`); whoever is inside is a clipped "bust" card.

Narration: `voice/lines.py`. Staging: `src/z/story.ts` (20 shots, cameras) and `src/z/stage.ts`.

## Facts and caveats

- Chelsea-Bayern, Champions League quarter-final first leg, Stamford Bridge, 6 April 2005: Chelsea won 4-2 (6-5 on
  aggregate). José Mourinho was serving a two-match UEFA touchline ban (which also kept him out of the dressing room)
  after his remarks about referee Anders Frisk.
- Mourinho told the story himself on beIN Sports in January 2019 (fourteen years later): he went into the dressing room
  at midday for a 7 pm game to be there when the players arrived; to get him out, the kit man Stewart Bannister put him
  in the laundry basket with the lid a little open; UEFA people were following, so he shut it; "I couldn't breathe...
  when he opened the box I was dying".
- "Soy especial": at his Chelsea presentation in 2004 he said "I think I am a special one".
- Dramatization: the only source for the basket is Mourinho's own account. The socks, the faces and the timing of each
  gag are ours; the kit man is called "Stuart" in the narration (his name is written Stewart or Stuart depending on the
  source). No real likeness, crest or logo is drawn.

Sources:
- https://www.skysports.com/football/news/11095/11612678/jose-mourinho-explains-how-he-hid-in-laundry-basket-to-escape-ban-while-at-chelsea
- https://www.the42.ie/article.php?id=4450374
- https://www.uefa.com/uefachampionsleague/news/01a7-0e6cb4f26aca-da7212cdbb27-1000--mourinho-given-two-match-ban
- https://www.cmjornal.pt/desporto/detalhe/mourinho-diz-que-ia-morrendo-no-cesto-da-roupa
- https://bleacherreport.com/articles/2816716-jose-mourinho-discusses-hiding-in-laundry-basket-as-chelsea-manager-to-avoid-ban
