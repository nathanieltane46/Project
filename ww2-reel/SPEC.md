GOAL:    a stranger learns, in 30 s, how a dead man's fake briefcase fooled Hitler before Sicily, and wants to share it.
OUTPUT:  HyperFrames, 1080 x 1920, 30 fps
TIME:    30 s x 30 = 900 frames; no music (no source available), SFX only
LOOK:    ground: manila kraft #B08A55 with 6% fibre noise (SVG turbulence); sea scene #2E5B5E.
         ink #1C1712; accent red #B0241B, rubber stamps and one word per frame only.
         display: League Gothic, 120-300 px, tracking 0, uppercase; body: IBM Plex Mono 700, 40-48 px (the typewriter).
         medium: a 1943 intelligence dossier. Paper is typed (steps reveal), stamped (slam 0.16 s) and slid.
         shadow: 0 18px 30px rgba(0,0,0,.35) on paper objects only.
OBJECTS: rubber stamp (red border, rotated, ink texture); naval ID card (grey-blue card, photo box, typed fields);
         theatre ticket stub (perforated edge, "ADMIT ONE"); love letter (lined paper, "My darling", signed Pam);
         photo (white border, sepia, labelled Pam); leather briefcase (brown, handle, brass clasps, chain);
         secret letter (white, MOST SECRET header); submarine (dark silhouette, conning tower); coast (sand band);
         telegram (yellow form, pasted tape strips).
MOTION:  enter expo.out / power4.out 0.3-0.5 s; stamps power4.in 0.16 s; exits power3.in 0.25-0.3 s;
         typing: steps(N) on clip-path, 0.03 s a character; titles land and hold still.
SAFE:    every word inside y 288-1248, x 120-888 (x <= 780 below y 840).
SHOTS:   s1 0-3      hook: "THIS DEAD MAN FOOLED HITLER" on screen at frame 0; MOST SECRET stamp slams 0.5; whip up.
         s2 3-7      "Spring 1943. The Allies must invade" / SICILY; red pencil circle draws; "But Germany expects it".
         s3 7-11.4   "So they invent a man"; ID card types MAJOR WILLIAM MARTIN, ROYAL MARINES; "A fake officer. A real body."
         s4 11.4-15.2 ticket, letter, photo drop onto the file; "Love letters. Theatre tickets." / "A whole fake life."
         s5 15.2-19  briefcase; secret letter slides out: target GREECE & SARDINIA; "Chained to him: fake invasion plans"; case grows to fill frame.
         s6 19-23    sea floods in; submarine; dotted drift line to the Spanish coast at Huelva; "30 April 1943: set adrift off Spain" / "The papers reach the Germans".
         s7 23-27    telegram types MINCEMEAT SWALLOWED / ROD, LINE AND SINKER; "Hitler sends troops to Greece".
         s8 27-30    "10 July 1943" / "The Allies land in Sicily"; OPERATION MINCEMEAT stamp slams; hold.
FACTS:   all from the public record (Macintyre, "Operation Mincemeat"; UK National Archives): the alias, Royal Marines,
         pocket litter (Pam's letters, theatre ticket stubs, photo), briefcase chained to him, HMS Seraph released the body
         off Huelva on 30 April 1943, letters pointed to Greece and Sardinia, Germans got the papers via Spain,
         "swallowed rod, line and sinker" telegram to Churchill, Germany reinforced Greece, Sicily landings 10 July 1943.
BANNED:  dark void, glow, purple/blue gradients, cream paper + serif, three cards in a row, fade-and-slide-up on everything,
         moving titles after they land, logo in a corner, drawn faces (no photo of the real man exists to use).
QA:      t=0 hook readable; t=0.7 stamp landed; t=5.5 circle + both lines; t=10.5 card filled; t=14.5 three objects + both lines;
         t=18 letter readable; t=22.5 coast, sub, path; t=26.5 telegram + line; t=29.5 end card.
