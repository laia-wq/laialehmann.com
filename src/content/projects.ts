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
  /** Path under /public, or null while the real asset is missing. */
  src: string | null;
  alt: string;
  caption?: string;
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
          "Voice entry: say “twelve cans of corn and two bags of rice” and it becomes item lines to confirm, also at no per-use cost",
          "Receive and give out in a few taps, on shared tablets with a volunteer login",
          "Barcode scanning, including 14-digit case codes",
          "Counts that say how they're known: exact, approximate, or location only",
          "A needs list and food drives that update from stock",
          "Low-stock email alerts",
          "Best-before and frozen dates, programs, and ready-made boxes",
          "CSV import and export",
        ],
      },
      {
        heading: "What nonprofits asked for",
        text: ["I designed it by talking to local nonprofits and building a demo for each one. Reception House wanted barcode scanning, low-stock alerts and a “given to” field, and all three shipped within four days. Kinbridge's nutrition team asked for expiry prompts, which became programs and best-before dates the next day. Food4Kids sent their food value list, so I imported 117 items with dollar values, and their first logged donation was worth an estimated $249.40. Over the first three weeks I ran seven rounds of pilot feedback, and each one removed fields, jargon or steps."],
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
          "Postgres sends email through Resend, so a message from the contact form lands in my inbox the moment it's saved, and an hourly scheduled job sends low-stock alerts. The API key sits in Supabase Vault, and a failed email never blocks a save.",
          "Barcode scanning uses the browser's built-in detector and falls back to a WebAssembly reader on phones that don't have one, so it works on any phone.",
          "A load test with 90,000 stock movements showed that every page load scanned all organizations' rows and re-added the whole ledger. I added the missing indexes, kept a running balance up to date with a trigger, and moved the chart totals into the database. Today the stock query over 90,000 movements takes about 0.2 seconds, and the full set of chart totals about one second.",
          "There are 32 database migrations and 9 database test files, a WCAG 2.2 AA accessibility pass, and a generator that builds a realistic demo organization from a short spec file.",
          "To keep the tool free for nonprofits, photo and voice entry run on an open-weight vision-language model, Qwen3.8 27B, served by Ollama on my own NVIDIA DGX Spark (128 GB of unified memory) instead of a paid API. That removes the per-use cost and keeps the photos and transcribed sentences on hardware I control in Canada. The model is asked for structured output that's validated before the app uses it, and a volunteer confirms every suggestion, so a wrong guess is never saved silently.",
        ],
      },
      {
        heading: "Where it stands",
        callout: true,
        text: ["It's in the pilot stage: I've set up 20 organizations, and people at about 10 of them have signed in."],
      },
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
    media: [
      { src: "projects/physics/cloth-tear.webp", alt: "A spring mesh being pulled until it starts to tear" },
      { src: "projects/physics/apple.webp", alt: "A wireframe apple built from a spring mesh" },
      { src: "projects/physics/vortex.webp", alt: "Glowing particles spiralling into a vortex, leaving trails" },
      { src: "projects/physics/wave.webp", alt: "A wireframe sheet rippling in waves" },
      { src: "projects/physics/torus.webp", alt: "A wireframe torus" },
    ],
    object: "snow",
  },
  {
    id: 'bridgeway',
    title: 'Bridgeway',
    status: 'shipped',
    summary: 'UWPM ProdCon case competition: a lecture companion, shipped in one day.',
    body: [
      'Built in a single day for first-year students with learning differences. During a lecture you flag where you got lost, get an AI explanation at the depth you choose, then practise.',
      'Instructors only see anonymized trends, never individual students.',
    ],
    object: 'bridge',
  },
  {
    id: 'lily-and-rain',
    title: "Lilies & Rain",
    status: "in-progress",
    summary: "A planned tool that helps small towns find and apply for funding.",
    body: [
      "Small towns, townships and First Nations often miss funding they qualify for. A village of 500 has one clerk, no grant writer and no time to read a 40-page program guide. I've talked with people who work in local government to test this.",
      "In my design, a clerk types what the town needs, like a failing culvert. The tool shows a short list of programs that fit, marks ones with a match the town can't cover, and drafts an application from the town's own budget and minutes. A person reviews every draft. The home screen is a lily bulb in cross-section. The roots are documents on file, and the flower is the application.",
      "The hard part is that the research proves the problem, not the fix. One First Nations study blames forms and process, not software. So I'm testing by hand with a few towns before I build. Today it is a design and a plan.",
    ],
    stack: ["HTML", "CSS", "SVG"],
    object: "raindrop",
  },
  {
    id: 'lily-and-fire',
    title: "Lilies & Fire",
    status: "in-progress",
    summary: "A planned tool that gets small towns ready for disaster funding before a disaster.",
    body: [
      "When a flood or wildfire hits a small town, the same clerk who runs everything faces tight deadlines and a pile of recovery paperwork. Larger places have staff for this, and small ones don't. I've talked with people who work in local government about this.",
      "In my design, the work happens before the disaster. A town keeps its asset list, maps, insurance and budget in one place. After a disaster, the tool turns that file into the damage records recovery programs ask for, so a clerk starts from a full folder, not a blank page. I borrowed the idea from the fire lily, whose bulb is stored underground and blooms days after a fire.",
      "The open question is that nobody wants to prepare for a disaster that hasn't happened. A tool that matters once a decade is hard to keep current, so I'm working out how to make the preparation useful on ordinary days. Today it is an idea and a design direction, nothing built.",
    ],
    object: "flame",
  },
  {
    id: 'watif',
    title: 'Waterloo API + WatIf',
    status: 'in-progress',
    summary: 'An API for Waterloo deadlines and requirements, and an app built on it.',
    body: [
      'The Waterloo API gathers deadlines and requirements in one place. WatIf sits on top of it and helps students figure out what they want to do long-term.',
      'I hope to present it to Waterloo and get it adopted.',
    ],
    object: 'compass',
  },
  {
    id: 'pipe-swarm',
    title: "Pipe-Exploring Robot Swarm",
    status: 'in-progress',
    summary: "Small, simple robots that go into underground pipes through one opening, explore every branch on their own, and come back with a map and video.",
    body: [
      "Small, simple robots that go into underground pipes through one opening, explore the branches on their own, and come back with a map and video of what's inside.",
    ],
    lead: "I'm building a team of small, simple robots that go into underground pipes through one opening, explore the branches on their own, and come back with a map and video of what's inside.",
    sections: [
      {
        heading: 'The problem',
        text: [
          "Cities and inspection companies need to know what's going on inside their pipes, but a lot of a network is hard to reach today. Pipes branch, narrow and turn, and anything that goes in has to come back out.",
        ],
      },
      {
        heading: 'Where I am',
        text: [
          "I'm building a working demo now. The first goal is one robot that can explore a test pipe and find its way back out by itself. More robots come after that, splitting up the branches between them.",
        ],
      },
      {
        heading: "What's next",
        text: [
          "I plan to start a design team focused on making the best version of the robot: 3D-printing the parts, and finding ways to make it smaller and move more efficiently. The aim is a version good enough to take to investors.",
        ],
        callout: true,
      },
    ],
    object: 'blocks',
  },
  {
    id: 'brita-robot',
    title: 'Sink-finding robot',
    status: 'in-progress',
    summary: 'Real hardware that finds a sink and fills your Brita filter.',
    body: ['A robot that finds the sink on its own and fills your Brita filter.'],
    object: 'droplet',
  },
  {
    id: 'saas',
    title: 'SaaS from scratch',
    status: 'in-progress',
    summary: 'A SaaS model built from the ground up.',
    body: ['A software-as-a-service product built from the ground up.'],
    object: 'blocks',
  },
  {
    id: 'wrl',
    title: "Firmware for a VR Headset's Motion Sensor",
    status: "team",
    summary: "Connecting a motion sensor to a VR headset's Linux board.",
    body: [
      "I did firmware for a standalone VR headset at Waterloo Reality Labs, a student team. It is for the people who wear it and the teammates building its head tracking. It has to know the moment your head turns. A small motion sensor measures that, but on our Qualcomm RB5 board it had to be wired up, and Linux had to be told it existed.",
      "I worked with a teammate to finish every step on the task list for the sensor. I wired it to the board, then described it in the device tree, the file Linux reads at boot to learn what hardware is attached. If the pins in the file differ from the wires, the sensor stays silent. The sensor now answers its ID check.",
      "The hard part was that we had no written device-tree guide, and it was not settled which board pins the sensor could use.",
    ],
    highlights: [
      "The sensor answers its ID check on the RB5 board.",
    ],
    stack: ["Embedded Linux", "Device tree", "SPI", "Qualcomm RB5 board", "ST LSM6DSV16X motion sensor"],
    object: "chip",
  },
  {
    id: 'warg',
    title: 'WARG',
    status: 'team',
    summary: 'Autonomous drone vision and geolocation.',
    body: ['Working on vision and geolocation for autonomous drones. WARG is a 2× AEAC national champion.'],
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
  {
    id: 'physics-olympics',
    title: 'UBC Physics Olympics',
    status: 'community',
    summary: 'Team lead. A concave-mirror light design, top 10 of 30+ schools.',
    body: ['Led our team’s concave-mirror light design, placing in the top 10 of more than 30 schools.'],
    object: 'mirror',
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
  invite: 'Every yellow window is one of my projects. Click one to look inside.',
  scholarships: ["President's Scholarship of Distinction", 'Joyce A. Borrie and George W. Stevenson Memorial Scholarship'],
};
