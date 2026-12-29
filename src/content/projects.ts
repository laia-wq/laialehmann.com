/**
 * All site content lives here. To add a project, add an entry to `projects`.
 *
 * `object` picks the miniature that represents the project inside the globe
 * (see src/three/objects). Projects without a 3D object still appear in the
 * 2D index and the keyboard list.
 *
 * Anything wrapped in TODO(laia) is a placeholder waiting for real material.
 */

export type ProjectStatus = 'shipped' | 'in-progress' | 'team' | 'community';

export interface ProjectLink {
  label: string;
  href: string;
}

export interface ProjectMedia {
  /** Image path under /public (for a video: its poster frame), or null while the real asset is missing. */
  src: string | null;
  alt: string;
  caption?: string;
  /** A short clip under /public (mp4). Plays muted and looping like a GIF, only while on screen. */
  video?: string;
  /** Heading of the section to show it under. Without one it goes at the end of the write-up. */
  section?: string;
  /** Inside that section: show it right after this list item (0 is the first; -1 is before the list). Without one it goes at the end of the section. */
  afterItem?: number;
  /** Show the whole picture in a gallery instead of cropping it to the grid (for screenshots). */
  whole?: boolean;
}

/** A titled part of a longer write-up. */
export interface ProjectSection {
  heading: string;
  /** paragraphs before the list */
  text?: string[];
  /** how the list reads: features (lead: rest), steps (a short timeline), choices (cards) */
  kind?: 'features' | 'steps' | 'choices';
  list?: string[];
  /** paragraphs after the list */
  after?: string[];
  /** a highlighted box instead of plain text */
  callout?: boolean;
}

export interface Project {
  id: string;
  title: string;
  status: ProjectStatus;
  /** One line, shown under the title. */
  summary: string;
  /** Short paragraphs for the panel. */
  body: string[];
  /** Longer write-ups: an opening paragraph shown larger, then titled sections. */
  lead?: string;
  sections?: ProjectSection[];
  /** Concrete, verified results. */
  highlights?: string[];
  stack?: string[];
  links?: ProjectLink[];
  media?: ProjectMedia[];
  /** The main picture: top of the write-up and on the project's gallery card.
   *  Always the best shot from the pictures or videos given for the project. */
  cover?: ProjectMedia;
  /** Key of the 3D miniature. */
  object?: string;
}

export const statusLabel: Record<ProjectStatus, string> = {
  shipped: 'Built',
  'in-progress': 'In progress',
  team: 'Design team',
  community: 'Community',
};

export const projects: Project[] = [
  {
    id: 'squirrels-and-seeds',
    title: "Squirrels & Seeds",
    status: "in-progress",
    summary: "Inventory and donation tracking for small food banks and nonprofits.",
    lead: "Squirrels & Seeds is a tool that helps small nonprofits keep track of what comes in, what goes out, and what they need next. I built it after running two donation drives that moved about $50,000 in goods to libraries, Indigenous schools, shelters and families. It was a very satisfying experience, but keeping track of everything was hard, and with no real data I couldn't show what we'd achieved or see where we could have done more. I wanted nonprofits to have what I didn't: records they can learn from, so their impact can grow.",
    body: [],
    sections: [
      {
        heading: "What it does",
        kind: "features",
        list: [
          "Photo entry: take a picture of an item and an AI model suggests what it is, for a volunteer to confirm. There's no per-use cost, because the model runs on my own hardware",
          "Voice entry: say “twelve cans of corn and two bags of rice” and it becomes item lines to confirm, also at no per-use cost. It handles mixed bags, so “five bags, each with 4 packs of wipes and 5 bottles” becomes 20 and 25",
          "Receive and give out in a few taps, on shared tablets with a volunteer login",
          "A map of where things are: a room breaks down into shelves, tables and bins, up to five levels deep, with a picture of the label at any level. An item kept in a spot with a picture can show that picture in its details",
          "Barcode scanning, including 14-digit case codes",
          "Counts that say how they're known: exact, approximate, or location only",
          "A needs list and food drives that update from stock",
          "Low-stock email alerts, best-before and frozen dates, programs, ready-made boxes, and CSV import and export",
        ],
      },
      {
        heading: "What nonprofits asked for",
        text: ["I designed it by talking to local nonprofits and building a demo for each one. Reception House wanted barcode scanning, low-stock alerts and a “given to” field, and all three shipped within four days. Kinbridge's nutrition team asked for expiry prompts, which became programs and best-before dates the next day. Food4Kids sent their food value list, so I imported 117 items with dollar values, and their first logged donation was worth an estimated $249.40. Over the first three weeks I ran seven rounds of pilot feedback, and each one removed fields, jargon or steps. More recently I found the Map hard to get around myself, so I rebuilt it as a drill-down from rooms to shelves to bins and cut explanatory text from about ten screens."],
      },
      {
        heading: "How it's built",
        text: [
          "The front end is React, TypeScript and Vite. The backend is Supabase (Postgres), and the site is hosted on Cloudflare Pages. I started with a single-file prototype and rebuilt it on this stack before real organizations used it.",
          "The data is organized in layers: reference data like items, places and categories; plans like needs and drives; recorded events like receiving, giving out, moving, counting and correcting; and views calculated from those events. A few choices shaped the rest:",
        ],
        kind: "steps",
        list: [
          "Stock is a ledger that's only ever added to, not editable counts. A mistake is fixed with a reversing entry, so every number traces back to a record and history is never erased.",
          "Every save goes through a database function with a unique request ID, so a double tap or a retry can't record the same donation twice.",
          "Each organization's data is separated inside the database by row-level security, with dozens of policies, so isolation doesn't depend on app code getting it right. The data is hosted in Canada. Shared tablets use a restricted volunteer login, and staff sign in by emailed code, since email security scanners kept using up magic links.",
          "Places are a tree in Postgres, and a database trigger rejects loops, spots nested too deep, and spots placed in a different room. Pictures are shrunk in the browser and only fetched when a screen needs them, so lists stay quick.",
          "Postgres sends email through Resend, so a contact-form message reaches me the moment it's saved, and an hourly job sends low-stock alerts. The API key sits in Supabase Vault, and a failed email never blocks a save.",
          "Barcode scanning uses the browser's built-in detector and falls back to a WebAssembly reader on phones that don't have one, so it works on any phone.",
          "A load test with 90,000 stock movements showed that every page load scanned all organizations' rows and re-added the whole ledger. I added the missing indexes, kept a running balance up to date with a trigger, and moved the chart totals into the database. Today the stock query over 90,000 movements takes about 0.2 seconds, and the full set of chart totals about one second.",
          "There are 33 database migrations and 9 database test files, a WCAG 2.2 AA accessibility pass, and a generator that builds a realistic demo organization from a short spec file.",
          "To keep the tool free for nonprofits, photo and voice entry run on an open-weight vision-language model, Qwen3.8 27B, served by Ollama on my own NVIDIA DGX Spark (128 GB of unified memory) instead of a paid API. That removes the per-use cost and keeps the photos and transcribed sentences on hardware I control in Canada. The model is asked for structured output that's validated before the app uses it, and a volunteer confirms every suggestion, so a wrong guess is never saved silently. I also tried a faster model, which was about twice as fast but failed on roughly 1 request in 20, so I kept Qwen3.8, which had no failed requests in my tests. For mixed bags the model reports only the counts and multipliers it heard, and the code does the multiplying.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["It's in the pilot stage: I've set up 20 organizations, and people at 11 of them have signed in."],
      },
    ],
    cover: { src: "projects/squirrels/hero-poster.jpg", video: "projects/squirrels/hero.mp4", alt: "The Squirrels & Seeds website: “Know what's on every shelf”, next to a stock card for canned soup", caption: "The public website, squirrelsandseeds.com" },
    media: [
      { src: "projects/squirrels/tour-poster.jpg", video: "projects/squirrels/tour.mp4", alt: "A tour through the app's home, map, receive and give-out screens, using a demo organization", caption: "A short tour of the app, using a demo organization with made-up data", section: "What it does", afterItem: -1, whole: true },
      { src: "projects/squirrels/voice-poster.jpg", video: "projects/squirrels/voice.mp4", alt: "Typing “Do 2 of each. 10 baby bottles and 5 baby wipes” into voice entry, which turns it into two item lines", caption: "Voice entry: “Do 2 of each. 10 baby bottles and 5 baby wipes” becomes 20 bottles and 10 packs of wipes", section: "What it does", afterItem: 1, whole: true },
      { src: "projects/squirrels/voice-entry.webp", alt: "Receive a donation, with the sentence turned into two lines: 20 baby bottles and 10 packs of wipes", caption: "The lines it suggests, each one waiting for a volunteer to confirm", section: "What it does", afterItem: 1, whole: true },
      { src: "projects/squirrels/receive.webp", alt: "The receive screen: speak, take a photo of one item or of everything, or search and scan", caption: "Receiving: speak, take a photo, or search and scan", section: "What it does", afterItem: 2, whole: true },
      { src: "projects/squirrels/give-out-box-poster.jpg", video: "projects/squirrels/give-out-box.mp4", alt: "Adding a ready-made family food hamper to the give-out cart, then adjusting the amounts", caption: "Giving out a ready-made box, then adjusting the cart", section: "What it does", afterItem: 2, whole: true },
      { src: "projects/squirrels/map-poster.jpg", video: "projects/squirrels/map.mp4", alt: "Clicking from the list of places into a room, then a labelled spot, then an item kept there", caption: "The map: from a place to a spot, its label picture, and what's kept there", section: "What it does", afterItem: 3, whole: true },
      { src: "projects/squirrels/map-spot.webp", alt: "The “Diapers by size” spot with a picture of its label and the bins inside it", caption: "A spot with its label picture and the spots inside it", section: "What it does", afterItem: 3, whole: true },
      { src: "projects/squirrels/item-where.webp", alt: "An item's details showing the label picture of the bin it's kept in", caption: "An item showing the picture of where it's kept", section: "What it does", afterItem: 3, whole: true },
      { src: "projects/squirrels/item-details.webp", alt: "An item's details: how many are on hand at each place, and how full the spot is", caption: "Item details: stock at each place, and how each count is known", section: "What it does", afterItem: 5, whole: true },
      { src: "projects/squirrels/needs.webp", alt: "The needs page: stock running low next to needs posted by staff", caption: "Needs: what's running low, next to what staff have posted", section: "What it does", afterItem: 6, whole: true },
      { src: "projects/squirrels/phones.webp", alt: "The home, inventory, receive, give-out and map screens on a phone", caption: "The same app on a phone, for volunteers on shared devices", section: "What nonprofits asked for", whole: true },
      { src: "projects/squirrels/history.webp", alt: "History: totals received and given out, with charts over time", caption: "History: totals and charts calculated from every recorded event", section: "How it's built", afterItem: 0, whole: true },
      { src: "projects/squirrels/giveout-log.webp", alt: "The give-out log: every give-out with its items, who recorded it, and when", caption: "The give-out log, read straight from the ledger", section: "How it's built", afterItem: 0, whole: true },
      { src: "projects/squirrels/map-places.webp", alt: "The list of places: baby room, back storage, drop-off area, pantry and fridge, storefront", caption: "Places, each the top of its own tree of spots", section: "How it's built", afterItem: 3, whole: true },
      { src: "projects/squirrels/home.webp", alt: "The home screen of a demo organization: items looking fine, running low, the next drive and follow-ups", caption: "Home for a demo organization", section: "Where it stands", whole: true },
    ],
    stack: ["React", "TypeScript", "Vite", "Supabase (Postgres)", "Cloudflare Pages", "Resend", "Ollama", "Qwen3.8 27B", "NVIDIA DGX Spark"],
    links: [
      { label: "GitHub", href: "https://github.com/laia-wq/squirrels-and-seeds" },
      { label: "Live site", href: "https://squirrelsandseeds.com" },
    ],
    object: "acorn",
  },
  {
    id: 'signwise',
    title: "Signwise",
    status: "shipped",
    summary: "A webcam coach for practicing the ASL alphabet, with specific corrections for each letter.",
    lead: "I wanted to learn the ASL alphabet, and I found that a diagram can show you what a handshape should look like but can't tell you that your thumb is in the wrong place. Signwise is for beginners like me who are practicing fingerspelling alone. You make a letter at your webcam and it tells you what to fix.",
    body: [],
    sections: [
      {
        heading: "What it does",
        kind: "features",
        list: [
          "Learn A to Z plus \"I love you\", each with an illustrated handshape and step-by-step instructions.",
          "Get a specific correction when a letter is off, like \"curl index finger\", with the related fingers highlighted on screen.",
          "Practice J and Z, which involve movement, by tracing the letter's path with your fingertip after holding the starting shape.",
          "Spell your name letter by letter. You have to drop your hand between letters, so a double letter can't be counted twice from one pose.",
          "Take timed tests with the hints hidden, then retry only the letters you missed.",
        ],
      },
      {
        heading: "What reviewers pointed out",
        text: ["After I published it, two reviewers tried it and sent feedback. One sent screenshots where my A scored 100 even though the thumb was sticking out, bent away from the fist, or raised. The other's feedback was about how the app tracked the moving letters J and Z. For A, I added checks for where the thumb touches the hand, which way it points and how high it sits, and required the fingers to actually curl. For J and Z, I stopped requiring one fixed path size. The app now scales each traced path to the size of your hand, accepts quicker strokes (250 ms instead of 450 ms), and tolerates up to 180 ms of lost tracking. I wrote tests for each case the reviewers raised, plus wrong movements that should still fail."],
      },
      {
        heading: "How it's built",
        text: ["It's plain HTML, CSS and JavaScript modules with no build step, hosted on GitHub Pages. Google's MediaPipe Hand Landmarker finds 21 points on your hand in each camera frame, and everything after that is my own code."],
        kind: "steps",
        list: [
          "Each letter is a set of geometric rules: how straight each joint is, how far each fingertip reaches, which fingers touch, and where the thumb sits. Because the feedback comes from rules, the app can point to the weakest one and name the finger to fix, instead of only saying the letter is wrong.",
          "Distances are measured relative to the size of your palm, so hand size and distance from the camera matter less.",
          "The hard part was strictness. Loose rules let wrong shapes pass, and strict rules reject correct ones. A letter now counts when it scores 88 out of 100 and holds for 1.1 seconds, and failing a critical check caps the score at 84, so it can't pass.",
          "Camera frames are processed in the browser and are never recorded or uploaded. The MediaPipe library, its model and the fonts load from outside sites. Progress is saved in your browser.",
          "Automated tests cover the scoring, motion tracking, practice flow and saved progress, and they run before each deploy.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["It's live and free, but still experimental. The scores measure how well your hand fits my rules, not whether your signing is correct. Fluent signers haven't tested it letter by letter yet, and that's the next step before I'd call it reliable. It also covers only the alphabet, not ASL as a language."],
      },
    ],
    stack: ["JavaScript (ES modules)", "HTML", "CSS", "MediaPipe Hand Landmarker", "Node test runner", "GitHub Pages", "GitHub Actions"],
    links: [
      { label: "Try Signwise", href: "https://laia-wq.github.io/signwise/" },
      { label: "View on GitHub", href: "https://github.com/laia-wq/signwise" },
      { label: "LinkedIn post", href: "https://www.linkedin.com/feed/update/urn:li:activity:7516558611482079232/" },
    ],
    cover: { src: "projects/signwise/cover.webp", alt: "Signing Z at the webcam: the tracked hand points are drawn over the video, the fingertip leaves a cyan trail, and the match score reads 78", caption: "Tracing Z: the app follows the fingertip and scores the shape as it goes" },
    media: [
      { src: "projects/signwise/home.webp", alt: "Signwise's home page: “Your first signs start here”, the A to Z letter grid and the illustrated handshape for A", caption: "The home page, with a letter grid and an illustrated handshape for each letter", section: "What it does" },
      { src: "projects/signwise/clip-practice.jpg", video: "projects/signwise/clip-practice.mp4", alt: "Practising V at the webcam: the tracked hand points are drawn over the video and the match score climbs from 30 to 100", caption: "Practising V: the score climbs as the fingers settle into the shape, then it has to hold steady", section: "What it does" },
      { src: "projects/signwise/motion-letter.webp", alt: "The lesson for J: the handshape with an arrow for the hook, the steps, and the camera panel", caption: "J has a movement, so its lesson explains how to trace it", section: "What it does" },
      { src: "projects/signwise/clip-motion.jpg", video: "projects/signwise/clip-motion.mp4", alt: "Signing Z in a test: the index fingertip draws a cyan trail as it traces the letter", caption: "Tracing Z in a test: the fingertip leaves a trail as the app follows the path", section: "What it does" },
      { src: "projects/signwise/clip-test.jpg", video: "projects/signwise/clip-test.mp4", alt: "The last letter of a five-letter test, then the result: 5 of 5 letters correct", caption: "Finishing a five-letter test", section: "What it does" },
    ],
    object: "hand",
  },
  {
    id: 'forest-loss',
    title: "Forest Loss Detection from Satellite Imagery",
    status: "shipped",
    summary: "A model that compares satellite images from 2018 and 2025 and marks where forest was lost.",
    lead: "This was my first machine-learning project. Forest loss is easy to talk about and hard to see, and I wanted a way to look at the same piece of land in two different years and point to exactly where trees disappeared. Nobody asked me to build it. I picked the problem because it mattered to me.",
    body: [],
    sections: [
      {
        heading: "The problem",
        text: ["My first attempt used a ResNet18 classifier trained on EuroSAT, a set of 27,000 small RGB satellite tiles labelled by land use. It scored 94.72% on its own test set, which looked great. But when I compared its forest-loss guesses against the Hansen Global Forest Change maps, mean F1 was only 0.42, mostly because it missed so much real loss. Knowing \"this tile is forest\" isn't the same as knowing \"this forest is gone.\""],
      },
      {
        heading: "What I did",
        text: ["I switched to a Siamese U-Net, a model built for comparing two images. It takes Sentinel-2 imagery of the same place from 2018 and 2025 and outputs a probability of forest loss for every pixel.", "My first version trained on 6 regions and 1,734 patches. It reached about 0.70 F1 on validation, then fell apart on Greece, a region it had never seen: recall was 0.012, so it found almost none of the loss. I fixed that mostly with data and balance, not a bigger model. I grew the training set to 30 regions and 10,303 patches, sampled evenly across regions and across low, medium and high-loss patches, and changed the loss so missed pixels cost more than false alarms."],
      },
      {
        heading: "How it's built",
        text: ["The pipeline is Python and PyTorch, with imagery exported from Google Earth Engine and read with Rasterio. I trained the final model on an NVIDIA DGX Spark."],
        kind: "steps",
        list: [
          "Both years go through the same shared encoder, and the model compares their features by absolute difference before a U-Net decoder turns that into a loss map. Sharing the encoder means both dates are described the same way, so the difference reflects change and not two different feature extractors.",
          "I used six Sentinel-2 bands instead of plain RGB, adding near-infrared and two shortwave-infrared bands, because those show vegetation changes that are hard to see in visible light.",
          "The loss combines binary cross-entropy with Tversky loss (α 0.4, β 0.6), which weights misses more heavily than false positives. I picked the final threshold of 0.15 on validation regions only.",
          "I kept three regions (Australia, Chile and Greece) out of training and tuning entirely and tested on them once at the end.",
        ],
      },
      {
        heading: "What I found",
        text: ["On Greece, F1 went from 0.025 to 0.399 and recall from 0.012 to 0.254. Across the three held-out regions, macro F1 was 0.35. Chile did best at 0.54. Australia was weakest at 0.11, where only 0.09% of the area actually lost forest.", "That spread is the main lesson. One threshold doesn't fit a landscape that barely changed and one that lost nearly half its tree cover. The labels also measure tree-cover loss, which includes logging, fire and storms, not only permanent deforestation."],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["It's finished, and I'm not updating it. The repository has both notebooks, the results and example predictions from 20 regions. It also has a Gradio app for comparing imagery, labels and predictions patch by patch. The app runs locally, and you need to supply the trained checkpoint and prepared data, since those were too large for GitHub."],
      },
    ],
    stack: ["Python", "PyTorch", "Torchvision", "Rasterio", "Google Earth Engine", "Sentinel-2", "Hansen Global Forest Change", "Gradio", "NVIDIA DGX Spark"],
    links: [
      { label: "View on GitHub", href: "https://github.com/laia-wq/forest-loss-detection" },
    ],
    cover: { src: "projects/forest/app.webp", alt: "The Gradio app on an Alberta patch: 2018 and 2025 imagery, the Hansen loss label, the model's prediction and a coloured overlay, with precision 0.922, recall 0.999 and F1 0.959", caption: "The Gradio app on one patch from Alberta. This patch was in the training set, so it shows how the app works, not how the model does on new places" },
    object: "forest",
  },
  {
    id: 'physics-engine',
    title: "2D Physics Engine & Wireframe Art",
    status: "shipped",
    summary: "A 2D particle physics engine I wrote from scratch in C++, which turned into a tool for making wireframe art.",
    lead: "Most physics libraries hide the math, and I wanted to understand what actually happens inside one: how things move, how collisions are found and resolved, and how springs and constraints hold shapes together. So I built my own, using SFML only to open a window and draw. Partway through, the spring meshes started to look like drawings, and the project became half physics engine, half art tool. I spent about three weeks on it, from late August to mid-September 2026.",
    body: [],
    sections: [
      {
        heading: "What it does",
        kind: "features",
        list: [
          "Throw, drag, pin, inspect, connect and delete particles directly with the mouse, and step the simulation one tick at a time while paused.",
          "Add gravity, wind, electric charge, attractors, repulsors and vortices, and move them around while the scene runs.",
          "Build chains, hanging meshes and webs from springs, then pull on them or cut them until they tear.",
          "Open preset scenes that go from basic collisions up to wireframe art: a torus, a Möbius strip, a wave surface, an apple, a windblown tree and a city on rolling hills.",
          "Switch to a Canvas view that leaves fading trails behind moving particles.",
        ],
      },
      {
        heading: "How it's built",
        text: ["It's C++17 with SFML 3 for drawing, Dear ImGui for the control panels, and CMake. The code is split into a physics library, scene builders, a renderer and the app itself. That split meant I could test the physics and scenes without opening a window."],
        kind: "steps",
        list: [
          "The simulation runs at a fixed 120 steps per second, separate from the frame rate, so it behaves the same on a fast or slow screen.",
          "Collisions between circles are resolved with mass-based impulses, with mass scaling with the radius squared.",
          "A uniform grid narrows down which pairs of particles could be touching. My benchmark first confirms the grid finds the same contacts as checking every pair, then times both. At 1,000 particles it cut 499,500 possible pairs to 1,957 candidates and was 2.62 times faster. At 100 particles the grid was actually slower, because building it costs more than it saves.",
          "The 3D-looking scenes are real 3D surfaces projected onto the 2D screen. Every point becomes a particle and every edge a spring, so the art still reacts to wind and can be torn apart.",
          "Ten automated test suites and the benchmark check run on every push through GitHub Actions.",
        ],
        after: ["The hardest bug came from my biggest scene. The city on rolling hills dropped to 4 frames per second, because each physics step took about 10.8 ms against an 8.3 ms budget. The engine kept trying to catch up on missed steps, which made it fall even further behind. I capped it at two physics steps per frame and dropped the backlog, and it stayed responsive without shrinking the scene.", "Getting it into other people's hands was its own problem. My first build only ran on my laptop, because it pointed at libraries in my own Homebrew install. The release script now bundles those libraries into the app, signs it and runs the tests before packaging."],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["It's finished. Version 1.0.0 is a downloadable app for Apple-silicon Macs, about 1.1 MB zipped, and the source builds on Intel Macs too. The app isn't notarized by Apple, so macOS asks for an extra click the first time you open it. I don't plan to add more features."],
      },
    ],
    stack: ["C++17", "SFML 3", "Dear ImGui (ImGui-SFML)", "CMake", "CTest", "GitHub Actions"],
    links: [
      { label: "View on GitHub", href: "https://github.com/laia-wq/physics-engine" },
      { label: "Download for macOS", href: "https://github.com/laia-wq/physics-engine/releases" },
      { label: "Video", href: "https://www.linkedin.com/feed/update/urn:li:activity:7505786197143703553/" },
    ],
    cover: { src: "projects/physics/tree.webp", alt: "A wireframe tree, built from springs, bending in the wind above a strip of ground", caption: "The windblown tree preset: every branch is a chain of particles and springs" },
    media: [
      { src: "projects/physics/clip-tear.jpg", video: "projects/physics/clip-tear.mp4", alt: "Dragging a point in a large spring mesh, which stretches and ripples outward", caption: "Grabbing a spring mesh and pulling it out of shape", section: "What it does" },
      { src: "projects/physics/clip-trails.jpg", video: "projects/physics/clip-trails.mp4", alt: "Particles orbiting a point field, drawing looping flower shapes with their trails", caption: "Particles orbiting a field point in the Canvas view, drawing with their trails", section: "What it does" },
      { src: "projects/physics/clip-vortex.jpg", video: "projects/physics/clip-vortex.mp4", alt: "Scattered particles being pulled into a spinning vortex", caption: "Turning on a vortex and an attractor", section: "What it does" },
      { src: "projects/physics/clip-gallery.jpg", video: "projects/physics/clip-gallery.mp4", alt: "Flipping through wireframe presets: a heart, a sphere, a wave surface, a city on hills and a tree", caption: "Flipping through the wireframe presets", section: "What it does" },
      { src: "projects/physics/terrain.webp", alt: "A wireframe city of boxes on rolling hills", caption: "The city on rolling hills, the scene that broke the frame rate", section: "What it does" },
      { src: "projects/physics/controls.webp", alt: "The engine's control panels next to its preset gallery", caption: "The Dear ImGui control panels and the preset gallery", section: "How it's built" },
    ],
    object: "snow",
  },
  {
    id: 'lily-and-rain',
    title: "Lilies & Rain",
    status: "in-progress",
    summary: "A grant eligibility checker for small Ontario towns and other small organizations.",
    lead: "Lilies & Rain tells a small town which grants it actually qualifies for, and shows the exact line of each program's rules behind the answer. I started it after Squirrels & Seeds, because I wanted to look for a real gap instead of a convenient one. Small towns often have one or two staff handling everything, with no time to read every funding program. People now ask a chatbot, get told they qualify, and find out later that the written rules say otherwise.",
    body: [],
    sections: [
      {
        heading: "What I heard first",
        text: ["Before writing code I talked with four people who help small municipalities find and win funding, and emailed a dozen towns and regional contacts. Two things came up more than once:"],
        kind: "steps",
        list: [
          "Small towns often do apply, then lose to bigger places because the application is thin. One town had no letters of support and no partners.",
          "Chatbots can match a town to a program it isn't eligible for, and keeping a list of programs current is the hard part, because programs change with every government and every April 1.",
        ],
        after: ["One small town also told me it already finds and wins its grants, so this isn't a problem for every town."],
      },
      {
        heading: "What it does",
        kind: "features",
        list: [
          "It asks 15 questions, like population, county and what the project is. Any question can be skipped, and a skipped answer shows as “unclear” instead of a guess.",
          "It checks the answers against 20 Ontario programs and sorts them into likely fit, possible fit and not a fit, each with the quoted rule and a link to the program page.",
          "It says whether a program is open or closed. Three of the 20 have no application at all, because the money goes to towns by formula, and the tool says so instead of telling a town to apply.",
        ],
      },
      {
        heading: "How it's built",
        text: ["It's Python using only the standard library, with a small web form on top. The main choices:"],
        kind: "steps",
        list: [
          "Each program is a JSON file with the saved text of its official page, and a validator fails if any quoted rule isn't word for word in that page, so the tool can't cite a rule that isn't there.",
          "Rules that code can check, like a population cutoff or a list of eligible counties, are 55 tests attached to a quoted rule, so most answers never touch a model.",
          "A model reads the rules code can't check, like “must have private sector support”, against a short project description. It can only make a result more cautious, and every answer must quote words from the rule or the description, or it's thrown out.",
          "The model connects through any OpenAI-compatible endpoint, so it can run on my own machine instead of a paid service.",
          "My first test caught a real error: the tool called a city of 250,000 a likely fit for a general grant, because that page gives no cutoff. I added a review flag so formula programs never return a plain “likely fit”.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["I've been working on this since mid-November. The first weeks went to research and interviews, and the code came in late December. It's an early prototype that runs end to end. It passes 38 checks across 10 made-up applicants, but I wrote the expected answers myself, so that's a smoke test, not proof. I haven't run the model step against a real model, and no town has used the tool yet. Next I want to show it to people who apply for grants and see where it's wrong."],
      },
    ],
    stack: ["Python", "JSON", "HTML"],
    object: "raindrop",
  },
  {
    id: 'lily-and-fire',
    title: "Lilies & Fire",
    status: "in-progress",
    summary: "A tool to help small towns get ready for disaster funding before a disaster.",
    body: [],
    sections: [
      {
        heading: "Where it stands",
        callout: true,
        text: ["Still working on it, sorry!"],
      },
    ],
    object: "flame",
  },
  {
    id: "watif",
    title: "Waterloo API & WatIf",
    status: "in-progress",
    summary: "A degree planner that shows what breaks when you change your plan.",
    lead: "WatIf lets a student move, fail or add a course and see what that does to the rest of their degree. I'm a first-year engineering student, and I started it because my university's rules are published for people to read, not for software to check. Its open data service gives prerequisites as plain text and has no degree requirements at all. So most of the project is a rules engine that turns the official wording into something a program can test, with a planner on top. It covers my own program and entry year first.",
    body: [],
    sections: [
      {
        heading: "What it does",
        kind: "features",
        list: [
          "All eight terms on one page: if I move one third-year course from 3A to 4A, it tells me that a 3B course depends on it, and links to the official page",
          "Offering warnings: it flags a course that hasn't recently run in the season you picked. That's a warning and not an error, because future schedules aren't published",
          "Term averages: it projects them from the grades you enter, and whether you could move on to the next term",
          "Specializations and options: it tracks progress toward 4 specializations and 13 engineering options, and lists what's missing",
        ],
      },
      {
        heading: "How it's built",
        kind: "steps",
        text: [
          "The engine is Python with Pydantic, behind a FastAPI service. The planner is Next.js, React and TypeScript, and contains no academic rules of its own. I set the scope and the reliability requirements. No AI model decides whether a plan is valid. A few choices shaped the rest:",
        ],
        list: [
          "Every check answers yes, no or unknown. Unclear wording is kept as written and reported as unknown, because a wrong green check is worse than no answer.",
          "An ordinary parser reads the rules, so the same text always gives the same result. It handled 118 of the 121 rules from my program's course pages, and a separate check looks for any course code, level or grade it dropped.",
          "One elective can fit several requirements, so filling slots in order can report a gap that isn't there. The engine uses bipartite matching to find the best assignment, tested against brute force on 120 random course sets.",
          "Each approval is tied to a fingerprint of the rule's text and structure, so a changed rule goes back to review. Across four years of real course data, 80 to 88% of rules stayed identical from one year to the next, so most approvals should carry over.",
        ],
      },
      {
        heading: "What I found",
        text: [
          "The official pages don't always agree. Nine of my program's 39 required courses are scheduled in a term when their own course page says you can't take them. The engine reports those as conflicts between sources instead of blaming the student's plan.",
          "Going past my own program was harder. The engine now loads all 5,150 undergraduate courses, with 4,730 rules between them. About 85% parse completely, but 1,361 of those name groups of students that the engine can't match to programs yet, so the answer there is often unknown.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: [
          "It's a working prototype that runs locally. It isn't online and has no users yet. The automated tests pass, but no person has reviewed the rules, so it never calls a plan fully valid. Degree requirements cover only my program, and minors and exchanges aren't supported. The next step is for me to check the 62 rules behind my required courses by hand.",
        ],
      },
    ],
    stack: ["Python", "FastAPI", "Next.js", "TypeScript"],
    object: "compass",
  },
  {
    id: "pipe-swarm",
    title: "Pipe-Exploring Robot Swarm",
    status: "in-progress",
    summary: "Small robots that explore branching pipes and find their own way home.",
    lead: "Swarm is a project to map buried pipes with a team of small, simple robots instead of one big one. I saw a film when I was younger where lots of tiny robots did complex things together, and I wanted to build a version that solves a real problem. Pipes seemed like a good fit: they branch, radio fades underground, and cities already pay to inspect them, about US$4 per foot in public bids. So far I have one working prototype and a simulator for the full team.",
    body: [],
    sections: [
      {
        heading: "The problem",
        text: [
          "Robots that fit in 6-inch pipe already exist, and one lists for about US$32,500, so being small isn't enough. What I want to test is whether several cheap robots can go in through one opening, split up at the junctions and cover a whole network.",
        ],
      },
      {
        heading: "What I did",
        text: [
          "I chose the problem, set the rules the robot follows, and put together the robot and test pipe. The robot, battery and controller cost $134 CAD, shipping included.",
          "The rules are simple: take a branch nobody has tried, back up at a dead end, go home while there's enough battery, and call for help if stuck. In a dry 8-inch test pipe, the prototype reaches a junction, explores both branches and returns to the entrance by itself.",
        ],
      },
      {
        heading: "How it's built",
        kind: "steps",
        text: [
          "The robot is a ready-made Cutebot Pro base with a micro:bit V2, programmed in TypeScript through MakeCode. I bought the base so the time went into behaviour, not wiring. The simulators are plain JavaScript.",
        ],
        list: [
          "The robot saves the direction and length of each pipe it drives, then follows that list backwards to get home.",
          "It reverses out of dead ends, because at about 17.5 cm corner to corner it barely fits sideways in an 8-inch pipe. It only turns at junctions.",
          "The software can't read the battery level, so the robot works from a distance and time budget and keeps 1.5 times what the trip home should need.",
          "It can't see side openings, so a black square on the floor marks each junction. Real pipes don't have those, so the next version needs side sensors.",
          "The same code that runs on the robot also runs against simulated pipes. It got home in all 1,000 random networks with up to 3% wheel slip, but only 237 of 300 with up to 10%, so slip is the main weakness.",
        ],
      },
      {
        heading: "What the simulations showed",
        text: [
          "These results depend on assumed ranges and failure rates, not field data.",
          "In networks with 480 metres of pipe, 20 robots mapped 31% with a 120 metre range and 93% with 300 metres. Making robots five times more likely to get stuck cut the pipe filmed by five robots from 70% to 32%.",
          "My first comparison was too kind to the swarm: it assumed about half the pipe was too narrow for a large robot, but two Canadian city tenders showed 4% and 14%. With 4 to 12% narrow pipe, ten small robots mapped 88% and one large robot about 56%. Doubling the large robot's battery brought it to 78 to 84%, nearly a tie.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: [
          "It's an early prototype. One robot works in a dry test pipe, and the team of robots only exists in simulation. It isn't waterproof and has no camera yet. No city or inspection company has tried it. Next is a second robot, so the two can split up at a junction.",
        ],
      },
    ],
    stack: ["micro:bit", "TypeScript", "MakeCode", "JavaScript"],
    object: "blocks",
  },
  {
    id: "brita-robot",
    title: "Pitcher-Filling Robot",
    status: "in-progress",
    summary: "A countertop machine that works the kitchen tap, fills a water filter pitcher and sends a notification when it's done.",
    lead: "I don't like the taste of my tap water, so I use a filter pitcher, and I never seem to have time to fill it. It's a slow job for something so small: you fill the top, wait for it to drain, then fill it again. I built this robot to do the whole thing without me standing there, and without leaving the tap running while the filter drains.",
    body: [],
    sections: [
      {
        heading: "The problem",
        text: [
          "Lifting the pitcher is the obvious approach, and it's the one I dropped first. A typical 6-cup pitcher holds 1.4 L and weighs roughly 2.2 kg full, while a popular low-cost robot arm is rated for about 0.5 kg. So the pitcher never moves. The robot brings the water to it.",
          "My first full design drove itself to the sink and used an arm to work the tap. The estimate came to about C$1,150. For a normal lever tap, one motor is enough, so I cut the design down to a machine I place by the sink myself, estimated at about C$150.",
        ],
      },
      {
        heading: "How it works",
        text: [
          "A tub sits in the sink under the tap. The robot opens the tap, closes it when the tub is full, and pumps the water into the pitcher. Then it waits with the tap off until the filter has drained, and repeats until the pitcher is full. If something looks wrong, like no water arriving, it sends me a notification instead of carrying on.",
        ],
      },
      {
        heading: "How it's built",
        kind: "steps",
        text: [
          "The controller is an ESP32-S3, which reads the sensors, runs the pump through a relay and sends notifications over Wi-Fi using ntfy. A few choices shaped the rest:",
        ],
        list: [
          "A scale under the pitcher tells the robot when to stop, but it can't tell when to refill, because the total weight stays the same while water drains through the filter. A distance sensor above the top compartment covers that, and a second one watches the tub.",
          "Pumping replaced my earlier idea of pouring cup by cup. With a 0.7 L tub, 1.4 L takes 4 tap movements instead of about 12, and if each movement worked 95% of the time, the odds of a clean run would go from about 54% to 81%.",
          "The motor is strapped to the part of the tap that doesn't turn and moves the handle through a stiff rod. It pushes against the tap itself, so nothing can slide around on the counter.",
          "I sized the tap motor from the handle force. A 20 kg·cm servo on a 3 cm arm, run at half its rating, should manage about 2 kg of pull by my calculation, compared with about 0.7 kg for the three-motor arm I'd considered.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: [
          "It's a first prototype for one lever tap. I haven't run enough trials to quote a success rate. It also has a known weak spot: if the power cuts out while the tap is open, the water keeps running, so I only use it when I'm nearby.",
          "The longer-term goal is a robot that can find and work a tap in a kitchen it has never seen. The print files for the next step are ready: a three-joint arm based on the open-source SO-101, with a new mount at the end for swapping tools. It hasn't been printed yet.",
        ],
      },
    ],
    stack: ["ESP32-S3", "ntfy"],
    object: "droplet",
  },
  {
    id: 'wrl',
    title: "Motion Sensor Bring-up for a Standalone VR Headset",
    status: "team",
    summary: "Hardware description and data path for a motion sensor in a student-built VR headset.",
    lead: "Standalone is a team project to build a VR headset that runs on its own, without a PC attached. It runs Linux on a Qualcomm RB5 board and needs a motion sensor (an ST LSM6DSV16X IMU) so the headset can tell how your head moves. I'm on the firmware side. My part is teaching the board that the sensor exists and working out how applications will read its data. I took it on because how a Linux board discovers its hardware was a black box to me, and I wanted to open it.",
    body: [],
    sections: [
      {
        heading: "What I'm responsible for",
        text: ["The IMU work is split across the team. Wiring and the kernel driver belong to teammates. I own two pieces:"],
        kind: "features",
        list: [
          "The device tree configuration, which is the file that tells Linux which chip sits on which pins and how to talk to it.",
          "The userspace data path, meaning how applications get samples and timestamps once the driver exists.",
        ],
      },
      {
        heading: "How it's built",
        kind: "steps",
        list: [
          "The sensor sits on the board's SPI bus 17 (serial engine at address 0x88c000, GPIO 52 to 55), so my overlay switches that bus on, sets chip select to GPIO 55, and declares the IMU as a device on it.",
          "I wrote it as a device tree overlay, a small separate file merged in at boot, instead of editing the board's main tree. The base tree stays untouched and my change is easy to remove.",
          "SPI runs at 1 MHz for bring-up. The datasheet allows 10 MHz, but jumper wires are unforgiving, so I'll raise it once the link is stable.",
          "The overlay sets SPI mode 3, since the datasheet says the chip supports modes 0 and 3, and declares the interrupt as level high, since the datasheet says the chip's interrupt pin defaults to active high and push-pull.",
          "Linux already ships a driver that matches this chip's name, so it has to be blacklisted or it would claim the sensor before the team's own driver does.",
          "I compile the overlay with the device tree compiler as a syntax check before it goes near the board.",
        ],
      },
      {
        heading: "What I found",
        text: ["Qualcomm's own documents disagree about two pins. Its pin table lists GPIO 52 as MOSI and 53 as MISO, while its data sheet and the upstream board file say the opposite. I followed the board file and our wiring diagram. If the first read of the chip fails, swapping those two wires is the first thing to try."],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["In progress. The overlay is written, checked against the sensor datasheet and Qualcomm's pin table, and compiles. It hasn't been loaded on the board yet, so I can't say the sensor shows up. The first test is reading the chip's ID register, which should return 0x70. The data path work starts after that."],
      },
    ],
    stack: ["Embedded Linux", "Device tree", "SPI", "Qualcomm RB5", "ST LSM6DSV16X"],
    object: "chip",
  },
  {
    id: 'warg',
    title: 'WARG',
    status: 'team',
    summary: 'Autonomous drone vision and geolocation.',
    body: [],
    sections: [
      {
        heading: "Where it stands",
        callout: true,
        text: ["Still working on it, sorry!"],
      },
    ],
    object: 'drone',
  },
  {
    id: 'medtechresolve',
    title: "Swimmer Detection for a Rescue Boat",
    status: 'team',
    summary: "Testing whether an off-the-shelf detector can find people in the water, then running it on a robot.",
    lead: "I'm on a university robotics team building a boat that can find a person in trouble in the water and help them. My part is the vision side: finding out whether a standard object detector can spot swimmers well enough to rely on, then getting one running on the team's test rover so the rest of the system has a person to steer toward. I wanted a real number before the team built anything on top of it.",
    body: [],
    sections: [
      {
        heading: "The problem",
        text: ["Off-the-shelf detectors learn mostly from photos of people on land, taken fairly close. A swimmer seen from a boat is often just a head, partly underwater and far away. Nobody on the team knew how big that gap was."],
      },
      {
        heading: "What I did",
        text: ["I built a test set of 294 photos with 734 people in the water, mostly from public datasets plus 14 open-water photos a teammate took, and cleaned up the labels before measuring anything. I scored YOLO26 in three sizes at every confidence threshold from 5% to 95%, split by how big each person is in the frame. I tried fine-tuning it on swimmer data, and wrote the guide a teammate used to collect a second training set of 546 images. On the rover, I brought the camera driver over from the boat's code and wrote a node that runs YOLO on the live feed."],
      },
      {
        heading: "What I found",
        text: [
          "At its default threshold, the smallest model found 175 of the 734 people (24%), and 73% of its detections were real. Distance mattered most: it found 38% of people filling a large part of the frame and none of the smallest. The team asked about stricter thresholds, and at 70% precision rose to 90% but recall fell to 6%. Bigger models helped a bit, reaching 33% and 38% recall, but took 131 and 457 ms per image on a laptop CPU against 43 ms. None of them fixed far-away swimmers.",
          "My first fine-tune made things worse, dropping recall from 24% to 5%. On its own validation set it looked great (mAP50 of 0.89), but it had only trained on small, distant people, so it stopped recognising close ones. It went from finding 13 of the 14 open-water swimmers to none. What I took from it: a validation score only means something if the validation data looks like the real job.",
        ],
      },
      {
        heading: "How it's built",
        text: ["It's Python, Ultralytics YOLO26 and ROS 2 Humble on an Orange Pi 5 Plus."],
        kind: "steps",
        list: [
          "The evaluation script matches detections to labels at IoU 0.5 and reports recall, precision and F1 per threshold and size group, so every number here comes from one CSV.",
          "The second fine-tune freezes the first 10 layers, keeps the original output head and lowers the learning rate. It also masks out beach-goers one dataset left unlabelled, which had taught the first model that ordinary people are background.",
          "The YOLO node keeps only the newest camera frame and runs the model in its own thread, so a slow model skips frames instead of falling behind.",
          "Detections are stamped with the time the photo was taken, so they can be matched with LiDAR scans later.",
          "Ubuntu's OpenCV on the Pi needs an older NumPy than Ultralytics, so the camera and YOLO nodes run in separate Python environments from one launch file.",
          "The detection logic has no ROS imports, so its 11 unit tests run on a laptop without the robot.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["The camera node is merged and running on the rover. The YOLO node is merged too, and it passes its tests on my laptop, but it hasn't run on the Pi yet, so I don't have a real frame rate. The second fine-tune and the new training set haven't been tried. My results showed the team we need our own video filmed from boat height, and that's next."],
      },
    ],
    stack: ["Python", "Ultralytics YOLO26", "ROS 2 Humble", "Orange Pi 5 Plus"],
    cover: { src: "projects/rescue/real-world-cover.webp", video: "projects/rescue/real-world.mp4", alt: "The team's small test rover driving across a lab floor between cardboard boxes", caption: "The real world: the team's test rover driving between boxes" },
    media: [
      { src: "projects/rescue/own-world.jpg", video: "projects/rescue/own-world.mp4", alt: "A laptop showing a 3D map of the room, with walls and boxes as coloured blocks and the rover's position marked", caption: "Its own world: the room as the rover maps it, shown on a laptop", section: "Where it stands" },
    ],
    object: 'swimmer',
  },
  {
    id: 'community',
    title: "Community Work in North Vancouver",
    status: "community",
    summary: "Two donation drives, a youth housing council, and monthly community dinners during high school.",
    lead: "North Vancouver is one of the most expensive places to live in Canada. In high school I kept running into people it was squeezing. Some families couldn't easily afford good everyday things, and many young people expected to leave because they'd never afford a home there. These are the projects I took on in response. None of them solved the bigger problem, but each one made something a little easier for someone.",
    body: [],
    sections: [
      {
        heading: "The donation drives",
        text: ["I started a donation drive with help from a local organizer whose drive I had volunteered at before. Through her contacts, we collected items like returned online orders and lost-and-found goods, and stored them at a school. Every week I sorted what came in and took it where it fit."],
        kind: "features",
        list: [
          "Suitable books went to public libraries.",
          "Food went to under-funded Indigenous schools.",
          "Good-quality items and children's things went to an open drive, where any family could pick what they wanted for free.",
        ],
        after: ["The first person who came to the open drive had lost her home in a fire, along with most of what she owned. I let her look through everything privately and take whatever she needed. Our clothes and housewares didn't change her life, but they made a hard stretch a little easier. That's why I ran the drive again the next year, and showed a group of volunteers how to run it with me. Across the two drives, we moved about $50,000 worth of goods."],
      },
      {
        heading: "The youth council",
        text: ["I spent two years on a youth council run by our local member of the provincial legislature. It met weekly to give young people a say on problems in the province. We chose to focus on housing. I helped build a survey of young people in the area, and we collected hundreds of responses. A large majority said they felt little hope about housing and planned to leave North Vancouver to find something they could afford. I then researched what other regions had done to support young people in the same position. From that, I drafted policy and investment recommendations, including housing reserved for minors and young adults."],
      },
      {
        heading: "Community dinners",
        text: ["Once a month from 2023 to 2026, I volunteered as a cook at community dinners at my high school. They serve a free multi-course meal to lower-income families. I'd spend up to five hours cooking for more than 100 guests, which needed a Foodsafe Level 1 certificate.", "I also volunteered with my public library's teen advisory group, helping plan events like chess clubs and coding classes, and tutored students in STEM."],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["All of this happened before I moved to Waterloo for university. The donation drives later led me to build Squirrels & Seeds, a tracking tool for small nonprofits, because I had no real records of what our drives achieved."],
      },
    ],
    stack: ["Survey design", "Policy research", "Logistics", "Foodsafe Level 1"],
  },
  {
    id: 'wusa',
    title: "At-Large Member, WUSA Advocacy Committee",
    status: "community",
    summary: "I help review and vote on what Waterloo's undergraduate student association asks the university and government to change.",
    lead: "The Waterloo Undergraduate Student Association (WUSA) takes official positions on issues like student aid, sustainability and campus services, and uses them when it speaks to the university and the province. Most undergraduates never go to one of these meetings, but the positions are written in their name. I joined its Advocacy Committee in October 2026.",
    body: [],
    sections: [
      {
        heading: "What I'm responsible for",
        text: ["I'm one of three at-large members on the committee. The other members are mostly elected student leaders, faculty society executives and student senators. At-large members don't represent a faculty or a society, so my job is to bring in the view of an ordinary student."],
        kind: "features",
        list: [
          "Read draft advocacy positions before each meeting and come ready to question them.",
          "Raise concerns I hear from other students.",
          "Vote on positions before they go to WUSA's Board of Directors.",
        ],
      },
      {
        heading: "What I've worked on",
        text: ["The biggest item so far was WUSA's environmental sustainability position, which the committee voted on in late October. I voted for it.", "The position is built on WUSA's 2025 student survey on sustainability. In it, 91% of students agreed the university should adopt sustainable policies and practices. 45.2% said climate change had affected their mental health to some degree. Many said their own efforts felt small next to the impact of corporations and institutions. So the position asks the university to change systems rather than put the weight on individual students. That means clearer waste sorting and more composting, investments that match its sustainability commitments, and better communication about what already exists.", "The survey also showed that 61.3% of students neither agreed nor disagreed that the university was doing a good job on sustainability, and some recommended programs the university already runs. That points to a communication problem as much as a performance one, and the position treats it that way.", "Other topics this term have included student feedback on accessibility services."],
      },
      {
        heading: "How the committee works",
        text: ["The committee meets every few weeks, in person and online. Staff in WUSA's advocacy team help prepare the material. Each position is discussed, sometimes across more than one meeting, then voted on and sent to the Board. Most of the work is reading and judging. Does the position match what the survey data says students want? Is it asking the right body for something it can actually do?"],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["It's ongoing. I'm about two months into the role."],
      },
    ],
    stack: ["Policy review", "Student survey data", "Committee voting", "Public speaking"],
  },
];

export const person = {
  name: 'Laia Lehmann',
  role: 'Systems Design Engineering',
  intro:
    'Incoming Honours Systems Design Engineering student at the University of Waterloo, starting September 2026. I work across software, applied ML and hardware, and on community and nonprofit projects.',
  languages: ['Python', 'C++17', 'JavaScript / TypeScript', 'React', 'Node', 'HTML / CSS', 'SQL'],
  spoken: ['English', 'French (DALF C1)', 'Spanish', 'Catalan'],
  // From the 2026 résumé. Never add the phone number here.
  contact: [
    { label: 'LinkedIn', href: 'https://www.linkedin.com/in/laia-lehmann-5274a6334' },
    { label: 'Email', href: 'mailto:laia.lehmanngimenez@gmail.com' },
    { label: 'GitHub', href: 'https://github.com/laia-wq' },
  ] as ProjectLink[],
  /** Home page phrase: greeting, then "I build for <em>…</em>". */
  greeting: 'bona nit,',
  phraseLead: 'I build for',
  phraseEm: 'the overlooked.',
  tagLeft: 'systems design engineering',
  tagRight: 'recently: syde @uwaterloo',
  invite: 'every yellow window is one of my projects, click one to look inside',
  scholarships: ["President's Scholarship of Distinction", 'Joyce A. Borrie and George W. Stevenson Memorial Scholarship'],
};
