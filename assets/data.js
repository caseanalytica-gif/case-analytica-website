/* ==========================================================================
   Case Analytica: content data
   ==========================================================================
   HOW TO ADD A NEW VIDEO
   1. Copy one of the objects in VIDEOS below.
   2. Fill in title, category ("System" | "Restorative Justice" | "Rights & Process" | "Political / News"),
      format ("Short" | "Long-form"), and description.
   3. Once it's live on YouTube, paste the video ID into youtubeId
      (the part after "v=" in the URL, e.g. youtube.com/watch?v=XXXXXXXXXXX)
      and set published to true.
   4. Save this file. That's the entire publishing step. No rebuild needed.

   HOW TO ADD A NEW ARTICLE
   1. Duplicate articles/template.html, rename it to a short-slug.html
      (e.g. articles/bail-reform-explained.html), fill in the content.
   2. Add one entry to ARTICLES below with a matching "slug" (no .html, no spaces).
   3. Save. The articles page will pick it up automatically.
   ========================================================================== */

const VIDEOS = [
  {
    title: "402 Parole Denials in Six Months: New York's Earned Eligibility Certificate",
    category: "System",
    format: "Short",
    description: "New York law presumes release for people with an Earned Eligibility Certificate. From October 2025 through March 2026 the Parole Board denied certificate holders 402 times, by the state prison system's own count. Case Analytica is reading what the Board wrote.",
    youtubeId: "rs5Ji9Hy-lU",
    published: true
  },
  {
    title: "Conditional Release Now Passes Parole in NY Prisons. Who Checks the Housing Plan?",
    category: "System",
    format: "Short",
    description: "More people now leave New York state prisons on a conditional release date than by a Parole Board vote. The State Comptroller found 45% of people released in 2024 had no permanent home.",
    youtubeId: "EHx0rhnkyjA",
    article: "conditional-release-overtakes-parole-board-releases-ny",
    published: true
  },
  {
    title: "New York's Parole Board Is Less Likely to Release You If You're Not White. Here's the Data.",
    category: "Rights & Process",
    format: "Short",
    description: "A 2024 NYU Center on Race, Inequality and the Law report found New York's Parole Board about 32 percent less likely to release a person of color than a white person from 2022-2024, a gap 71 percent wider than the prior six years.",
    youtubeId: "",
    published: false
  },
  {
    title: "The Coalition That Passed Clean Slate Isn't Fighting to Finish It",
    category: "System",
    format: "Short",
    description: "The same coalition that spent four years passing New York's Clean Slate Act has moved its public campaigns to other bills, while the state still hadn't sealed a single record as of the most recent public hearing.",
    youtubeId: "",
    published: false
  },
  {
    title: "New York Knows Clean Slate's Sealing System Has a Bug. The Fix Is Stuck in Committee",
    category: "System",
    format: "Short",
    description: "New York's own court technology division says the Clean Slate Act can't process cases with more than one conviction on the same docket. The fix bill, S6492, has been stuck in committee since March 2025.",
    youtubeId: "",
    published: false
  },
  {
    title: "New York's Second Look Act Just Cleared Its First Committee Vote",
    category: "System",
    format: "Short",
    description: "S158 would let someone who served at least ten years ask a different judge for a sentence reduction. It passed the Senate Codes Committee 9-4 in May 2026, the furthest it's gotten since 2021.",
    youtubeId: "",
    published: false
  },
  {
    title: "New York Says It Doesn't Need More Money to Seal Your Clean Slate Record",
    category: "System",
    format: "Short",
    description: "In 2025 budget testimony, the agencies building New York's Clean Slate record-sealing system said they didn't need extra money or staff, and DCJS admitted it hadn't received a single record to seal yet.",
    youtubeId: "",
    published: false
  },
  {
    title: "NYC's Office of Community Safety: Mamdani's Campaign Promise Starts Becoming Real",
    category: "System",
    format: "Short",
    description: "Mayor Mamdani promised a $1.1 billion Department of Community Safety. Six months into the smaller office he actually built, here's the real money and the real response already reaching Black and Brown New Yorkers.",
    youtubeId: "",
    published: false
  },
  {
    title: "The Clean Slate Act New York Almost Passed vs. the One Hochul Signed",
    category: "System",
    format: "Short",
    description: "Clean Slate's waiting periods and Class A felony exclusion were negotiated into the bill before it passed, not added after. New York also has until November 2027 to actually build the system that seals a record.",
    youtubeId: "",
    published: false
  },
  {
    title: "New York Led the Nation in Reincarcerating People for Breaking Parole Rules",
    category: "System",
    format: "Short",
    description: "In 2018, New York sent nearly 5,800 people back to prison for a technical parole violation, not a new crime. Here's what the 2021 Less Is More Act changed, and what the data since shows.",
    youtubeId: "",
    published: false
  },
  {
    title: "NYC Landlords Can't Screen You Out for a Criminal Record First Anymore: The Fair Chance for Housing Act Explained",
    category: "Access to Justice",
    format: "Short",
    description: "Since January 2025, most NYC landlords can't ask about or run a criminal background check until after a conditional offer, and can only count convictions inside a specific lookback window.",
    youtubeId: "",
    published: false
  },
  {
    title: "New York Suspended Its Own Solitary Confinement Law. Here's What the HALT Act Still Says",
    category: "System",
    format: "Short",
    description: "New York's HALT Act caps solitary confinement at 15 consecutive days. In February 2025 the state suspended that cap in its own prisons, and a court fight over the suspension is still open.",
    youtubeId: "",
    article: "halt-act-solitary-confinement-suspended-ny",
    videoFile: "assets/video/halt-act-solitary-confinement-suspended-ny.mp4",
    poster: "assets/video/halt-act-solitary-confinement-suspended-ny-poster.jpg",
    published: true
  },
  {
    title: "What Is Your Right to a Speedy Trial in New York? CPL 30.20 and the Test Courts Actually Use",
    category: "Rights & Process",
    format: "Short",
    description: "New York guarantees a speedy trial under CPL 30.20, but there's no fixed number of days attached to it, unlike the separate statutory CPL 30.30 clock. Here's the five-factor test courts actually use.",
    youtubeId: "",
    published: false
  },
  {
    title: "What Happens If You Violate Probation in New York? CPL 410.70 Explained",
    category: "Rights & Process",
    format: "Short",
    description: "New York's probation violation hearing runs on a lower burden of proof than the case that put you on probation, with no jury and a judge deciding alone.",
    youtubeId: "",
    published: false
  },
  {
    title: "Can You Plead Guilty in New York Without Admitting You Did It? The Alford Plea Explained",
    category: "Restorative Justice",
    format: "Short",
    description: "New York allows a guilty plea without an admission of guilt, called an Alford plea, but courts have ruled it can still be held against you years later at parole.",
    youtubeId: "",
    published: false
  },
  {
    title: "New York Can Only Hold You 120 Hours on a Felony Complaint: CPL 180.80 Explained",
    category: "Rights & Process",
    format: "Short",
    description: "CPL 180.80 requires New York to release someone held on a felony complaint after 120 or 144 hours with no indictment or hearing, but only if someone actually files for it.",
    youtubeId: "",
    published: false
  },
  {
    title: "Police Can Take Your Cash Without Charging You: Civil Asset Forfeiture in New York Explained",
    category: "Rights & Process",
    format: "Short",
    description: "New York can seize cash, cars, and homes through a civil lawsuit that runs separately from any criminal case, and doesn't require a conviction to keep the property.",
    youtubeId: "",
    published: false
  },
  {
    title: "Your Old Marijuana Conviction May Already Be Expunged in New York (MRTA Explained)",
    category: "System",
    format: "Short",
    description: "New York automatically expunged a specific list of marijuana convictions starting in 2021, with no filing, no fee, and no notice sent to the people it affects.",
    youtubeId: "",
    published: false
  },
  {
    title: "What Happens If You Miss a Court Date in New York? The 30-Day Rule Nobody Explains",
    category: "System",
    format: "Short",
    description: "A missed court date and an active bench warrant are not the same emergency. New York's bail jumping law only becomes a separate charge if you don't turn yourself in within a specific statutory window.",
    youtubeId: "",
    published: false
  },
  {
    title: "Can NYPD Stop and Frisk You Without a Reason? CPL 140.50 and Floyd v. City of New York Explained",
    category: "Rights & Process",
    format: "Short",
    description: "Reasonable suspicion is a specific legal standard, not a phrase that excuses any stop. Here's what CPL 140.50 authorizes and what a 2013 federal ruling found NYPD was doing instead.",
    youtubeId: "",
    published: false
  },
  {
    title: "The Bet Every Plea Deal Is Making",
    category: "Restorative Justice",
    format: "Short",
    description: "A plea offer is priced on a guess about what you won't do. Here's the bet baked into every deal, and the question that tells you if it's a safe one.",
    youtubeId: "",
    published: false
  },
  {
    title: "Project Reset in New York: How a Desk Appearance Ticket Can Avoid a Criminal Record",
    category: "Restorative Justice",
    format: "Short",
    description: "Project Reset lets people arrested in NYC for a low-level misdemeanor avoid prosecution entirely by completing a short community program, but only if they find out about it before their court date.",
    youtubeId: "",
    published: false
  },
  {
    title: "How Long Can New York Take You to Trial? CPL 30.30 Speedy Trial Rules Explained",
    category: "Rights & Process",
    format: "Short",
    description: "CPL 30.30 doesn't guarantee a trial by a deadline, it sets a clock for when prosecutors have to say they're ready, and that clock has more exceptions than most people realize.",
    youtubeId: "",
    published: false
  },
  {
    title: "The Question Before You Plead Guilty",
    category: "Restorative Justice",
    format: "Short",
    description: "Almost every criminal case ends in a guilty plea, not a trial. Here's the question that can change that outcome.",
    youtubeId: "ed8sOleYkAE",
    published: true
  },
  {
    title: "Can NY Police Search Your Phone Without a Warrant?",
    category: "Rights & Process",
    format: "Short",
    description: "Riley v. California settled it in 2014: here's what that actually means at a traffic stop.",
    youtubeId: "H6cLZtvvHSg",
    published: true
  },
  {
    title: "NY's Clean Slate Act Explained: When Does YOUR Record Actually Seal?",
    category: "System",
    format: "Short",
    description: "Automatic sealing started in November 2024: the waiting periods and exclusions that decide if you qualify.",
    youtubeId: "2F6b0N3_06c",
    published: true
  },
  {
    title: "Restorative Justice vs. Prison: What's the Real Difference?",
    category: "Restorative Justice",
    format: "Short",
    description: "Prison asks how long. Restorative justice asks who was harmed and what they need.",
    youtubeId: "",
    published: false
  },
  {
    title: "What Actually Happens After an Arrest in New York State (Step-by-Step Guide)",
    category: "Rights & Process",
    format: "Long-form",
    description: "From arrest and booking through arraignment, discovery, and sentencing: the full process in plain language.",
    youtubeId: "",
    published: false
  },
  {
    title: "Public Defender vs. Private Attorney in NY: What Actually Matters",
    category: "System",
    format: "Short",
    description: "It's not 'public defender = worse lawyer.' Here's the real difference.",
    youtubeId: "",
    published: false
  },
  {
    title: "How Restorative Justice Diversion Programs Work in NY Courts",
    category: "Restorative Justice",
    format: "Short",
    description: "How a case gets paused or resolved outside standard prosecution, and why it varies by county.",
    youtubeId: "",
    published: false
  },
  {
    title: "3 Things to Say (and 3 to Never Say) at a NY Parole Hearing",
    category: "Rights & Process",
    format: "Short",
    description: "The Board is asking one question: is this person safe to release. What that means for what you say.",
    youtubeId: "",
    published: false
  },
  {
    title: "How to Prepare for a Parole Hearing in New York State (Full Guide)",
    category: "Rights & Process",
    format: "Long-form",
    description: "What the Board evaluates, how to build a release plan, and what to say in the room.",
    youtubeId: "",
    published: false
  },
  {
    title: "If ICE Detains Someone in New York, Do This First",
    category: "Political / News",
    format: "Short",
    description: "Immigration detention runs on different rules than a criminal arrest, including a free NY-funded legal resource.",
    youtubeId: "",
    published: false
  },
  {
    title: "What Is \"Raise the Age\" in New York: And Why It Matters for Teen Arrests",
    category: "System",
    format: "Short",
    description: "Why most 16 and 17 year olds no longer go straight into adult criminal court.",
    youtubeId: "",
    published: false
  },
  {
    title: "The Certificate Most People Never Ask For After a NY Conviction",
    category: "System",
    format: "Short",
    description: "A conviction can keep blocking jobs and licenses long after the sentence is over. Here's the Certificate of Relief from Disabilities, and why it has to be requested at sentencing.",
    youtubeId: "",
    published: false
  },
  {
    title: "Order of Protection in New York: What It Actually Restricts (Know Before You Break It)",
    category: "Rights & Process",
    format: "Short",
    description: "A criminal court order of protection isn't the same thing as a Family Court order, and violating it is its own separate crime.",
    youtubeId: "",
    published: false
  },
  {
    title: "How to Support a Loved One Incarcerated in NY (Visits, Mail, Commissary Explained)",
    category: "Rights & Process",
    format: "Short",
    description: "The practical rules nobody hands you a manual for.",
    youtubeId: "",
    published: false
  },
  {
    title: "Restorative Justice in New York: The Real Alternatives to Incarceration",
    category: "Restorative Justice",
    format: "Long-form",
    description: "Beyond 'lock them up' or 'let them off easy': the actual mechanisms running in NY courtrooms right now.",
    youtubeId: "",
    published: false
  }
];

const ARTICLES = [
  {
    slug: "nypd-subway-repeat-offender-figure-840-arrests-ny",
    title: "NYC Subway Fare Evasion: Black New Yorkers Were 63% of Arrests and 36% of Summonses",
    category: "System",
    stage: "system",
    date: "2026-12-24",
    cover: "race",
    coverStat: "63% vs 36%.",
    coverLine: "Black share of NYC subway fare-evasion arrests and summonses.",
    excerpt: "In seven quarters of NYPD reports, Black people were 63.2% of subway fare-evasion arrests and 35.6% of summonses. The NYPD's Patrol Guide makes earlier arrests a deciding factor in the next stop, and the NYPD has not said whether such arrests sit inside its claim that two-thirds of 840 people arrested for major subway crimes were repeat offenders.",
    image: "assets/photos/nypd-subway-repeat-offender-figure-840-arrests-ny.jpg",
    imageAlt: "Stainless steel turnstiles at the 34th Street IND subway station. No people are visible.",
    imageCredit: "Photo: Billie Grace Ward, Wikimedia Commons, CC BY 2.0"
  },
  {
    slug: "certificate-of-relief-counts-fell-since-2018-dcjs-ny",
    title: "New York Issued 47% Fewer Certificates of Relief in 2025 Than in 2018. State Prison Releases Fell 55%.",
    category: "System",
    stage: "system",
    date: "2026-12-10",
    cover: "counts",
    coverStat: "47% fewer.",
    coverLine: "Certificates of Relief, 2018 to 2025. State prison releases fell 55%.",
    excerpt: "DCJS counted 5,260 Certificates of Relief in 2018 and 2,777 in 2025, while DOCCS prison releases fell from 21,603 to 9,798. What the counts show, what DCJS said about them, and what they cannot tell you."
  },
  {
    slug: "rikers-closure-plan-2032-population-target-ny",
    title: "The Rikers Plan Sets 2032 for Closing. The Number That Decides It Is Who Gets Held",
    category: "System",
    stage: "system",
    date: "2026-11-20",
    cover: "dates",
    coverStat: "2032.",
    coverLine: "The 2019 law says 2027. Moving it takes a new law.",
    coverJump: "the-count",
    coverJumpLabel: "The count that decides it",
    excerpt: "The city's new plan to close Rikers Island aims for the end of 2032, more than five years after the 2019 law's August 2027 date. The plan's math depends on how many people are held, and a court process decides that number.",
    image: "assets/photos/rikers-island-aerial.jpg",
    imageAlt: "Aerial photograph of Rikers Island in the East River with LaGuardia Airport beyond it. No people are visible.",
    imageCredit: "Photo: Cdogsimmons, Wikimedia Commons, public domain"
  },
  {
    slug: "nypd-disbands-srg-protest-arrest-process-ny",
    title: "The NYPD Is Disbanding the Unit That Polices Protests. What Happens to Someone It Arrests Does Not Change",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-11-16",
    excerpt: "Mayor Mamdani announced the end of the NYPD's Strategic Response Group on Nov. 16, 2026. The charges, the appearance ticket and the sealing rules for a protest arrest come from state law, and the plan leaves them where they were.",
    image: "assets/photos/nypd-headquarters-one-police-plaza.jpg",
    imageAlt: "The brick tower of One Police Plaza, the NYPD's headquarters, against a blue sky. No people are visible.",
    imageCredit: "Photo: Kidfly182, Wikimedia Commons, CC BY 4.0"
  },
  {
    slug: "deaths-in-custody-rikers-state-prisons-parole-2026-ny",
    title: "New York Counted 9 Deaths at Rikers and 149 in State Prisons This Year. The State's List Names Them and Gives No Cause.",
    category: "System",
    stage: "system",
    date: "2026-11-12",
    excerpt: "Nine deaths in NYC jail custody and 149 on the state prison list so far in 2026, and what the Parole Board's numbers say about who goes home.",
    image: "assets/photos/rikers-island-aerial.jpg",
    imageAlt: "Aerial photograph of Rikers Island in the East River with LaGuardia Airport beyond it. No people are visible.",
    imageCredit: "Photo: Cdogsimmons, Wikimedia Commons, public domain"
  },
  {
    slug: "clean-slate-manual-review-form-not-available-ny",
    title: "The Clean Slate Fix for a Missed Sealing Is a Form. The Form Doesn't Exist Yet.",
    category: "Rights & Process",
    stage: "records",
    date: "2026-11-06",
    excerpt: "CPL 160.57 promises sealing within 30 days of a valid form. The court system says the form will come no later than November 16, 2027, and is not available now."
  },
  {
    slug: "certificate-of-relief-parole-office-handover-ny",
    title: "Just Released From Prison on Parole? Ask Whether a Certificate of Relief Was Issued",
    category: "Rights & Process",
    stage: "records",
    date: "2026-11-05",
    excerpt: "DOCCS prepares a Certificate of Relief from Disabilities for eligible people before release and sends the original to the parole office. Not everyone gets one, and the directive has no step that tells you. One account shows what happens when you ask."
  },
  {
    slug: "ny-counts-jail-every-day-no-public-clean-slate-sealing-count",
    title: "New York Counts Every Person in Its Jails Each Morning. I Cannot Find a Count of the Records It Has Sealed.",
    category: "System",
    stage: "records",
    date: "2026-11-02",
    excerpt: "New York City reported 6,665 people in its jails today. The state has until November 16, 2027 to seal eligible convictions under the Clean Slate Act, and Case Analytica found no published count of how many it has sealed. A records request is pending."
  },
  {
    slug: "misdemeanor-trials-new-prosecutors-experience-ny",
    title: "Do Young Prosecutors Practice on Misdemeanor Cases? They Do, and the Person Charged Pays",
    category: "Rights & Process",
    stage: "plea",
    date: "2026-10-30",
    excerpt: "A New York public defender says young prosecutors try low-level misdemeanors for experience. Case Analytica tested it against the record: 3 in 1,000 New York City misdemeanors reached trial in 2019, Queens says its new prosecutors get misdemeanor trials, and a misdemeanor conviction cuts annual earnings by an average of 16 percent."
  },
  {
    slug: "parole-denial-delays-clean-slate-jobs-housing-ny",
    title: "One Parole Denial in New York Pushes Back Freedom, Clean Slate, Work and a Home",
    category: "System",
    stage: "parole",
    date: "2026-10-20",
    cover: "years",
    coverStat: "3 more years.",
    coverLine: "A parole denial moves every date that comes after it.",
    coverJump: "what-you-can-do",
    coverJumpLabel: "What you can do",
    coverDonate: "Support the parole project",
    coverProject: "parole-reporting-project.html",
    excerpt: "A parole denial for someone holding an Earned Eligibility Certificate adds years inside, and Clean Slate's eight-year felony clock cannot start until release. On a 3-to-9 sentence, a record that could seal at year 11 waits until year 14. The Board turned down certificate holders 402 times between October 2025 and March 2026."
  },
  {
    slug: "conditional-release-overtakes-parole-board-releases-ny",
    title: "Turned Down for Parole in New York? Conditional Release Can Mean Twice the Time Inside",
    category: "System",
    stage: "parole",
    date: "2026-10-18",
    excerpt: "Conditional release, about 43% of New York prison releases, has passed Parole Board release at about 41%. On an indeterminate sentence, conditional release comes at two-thirds of the maximum, about twice the time to a first parole hearing, leaving less supervision for Less Is More to cut. DOCCS data shows 402 certificate interviews the Board did not approve in six months."
  },
  {
    slug: "nyc-snow-shoveler-jobs-no-background-check-clean-slate-ny",
    title: "Waiting on Clean Slate? NYC Pays $30 an Hour to Shovel Snow, and the Sign-Up Never Asked About a Record",
    category: "Rights & Process",
    stage: "records",
    date: "2026-10-13",
    cover: "snow",
    coverStat: "$30 an hour.",
    coverLine: "No record check at the sign-up.",
    coverJump: "where-to-sign-up",
    excerpt: "Still waiting for Clean Slate to seal your record? At DSNY's October 10 sign-up in Queens, the paperwork was tax forms, a Social Security card and proof of address. No background check, no fingerprints, no question about a record. Register by November 30."
  },
  {
    slug: "can-you-vote-with-a-criminal-record-ny",
    title: "Can You Vote With a Criminal Record in New York? What the Law Says",
    category: "Rights & Process",
    stage: "parole",
    date: "2026-10-12",
    imageAlt: "A Board of Elections sign at a New York City poll site reading Vote Here and Vote Aquí.",
    imageCredit: "Photo: Oleg Yunakov, Wikimedia Commons, CC BY-SA 4.0",
    excerpt: "In New York, a conviction stops you from voting only while you are in prison for a felony. On parole, on probation or home, you can vote, but a prison term cancels your registration, and the deadline to register again for November 3 is October 24."
  },
  {
    slug: "mental-health-court-diversion-ny-explained",
    title: "How Mental Health Court Works in New York, and Why It Depends on Which County You're Arrested In",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-10-10",
    excerpt: "A New York mental health court usually takes a guilty plea first, then treatment, and finishing generally gets the charges reduced or dismissed. About half of the state's 62 counties have no mental health court at all."
  },
  {
    slug: "ny-budget-diversion-funding-flat-no-mandate",
    title: "Four State Budgets, No Diversion Mandate. Alternatives-to-Incarceration Funding Is Where It Was in 2023.",
    category: "System",
    stage: "system",
    date: "2026-10-10",
    excerpt: "New York put $31.4 million into alternatives to incarceration in 2023 and $31.42 million in 2026. None of the four budgets required any court to divert a charge to treatment. The one change to diversion law was a repealed subdivision."
  },
  {
    slug: "treatment-court-expansion-act-mental-health-diversion-ny",
    title: "Half of New York's Counties Have No Mental Health Court. The Bill to Change That Was Refiled on September 23.",
    category: "Restorative Justice",
    stage: "pretrial",
    date: "2026-10-10",
    excerpt: "Outside New York City, a case can move to a neighboring county's mental health court only if the defendant asks and both district attorneys agree. The bill to put a diversion court in every county was refiled on September 23."
  },
  {
    slug: "nyc-city-job-vacancies-postings-clean-slate-ny",
    title: "The City Counted 15,530 Empty Jobs. Its Job Board Listed 3,821.",
    category: "System",
    stage: "records",
    date: "2026-10-09",
    excerpt: "New York City government had 15,530 vacant positions in April. On October 6 its job board listed 3,821. For someone with a conviction record, the law meant to help is unfinished, and the state has not published how many convictions it has sealed."
  },
  {
    slug: "ice-shooting-marble-hill-parole-danger-standard-ny",
    title: "DHS Says Its Officers Feared for Their Lives in Marble Hill. New York's Parole Board Has to Put a Danger Finding in Writing.",
    category: "System",
    stage: "parole",
    date: "2026-10-09",
    excerpt: "An ICE officer fired seven rounds at a car with a 5-year-old in the back seat. ICE says officers believed their lives were in danger. New York makes the Parole Board put its finding of danger in writing, in detail, and open to appeal. Here is the standard for the shooting, and who can review it."
  },
  {
    slug: "nyc-jobs-center-city-jobs-criminal-record-ny",
    title: "The Line for City Jobs Went Down the Block. What Chance Does Someone With a Record Have?",
    category: "Rights & Process",
    stage: "records",
    date: "2026-10-06",
    excerpt: "A long line formed on opening day at New York City's new jobs center. For a job seeker with a criminal record, the city's fingerprint check comes after the offer, and Clean Slate still hasn't finished sealing old convictions."
  },
  {
    slug: "parole-board-file-review-portfolio-ny",
    title: "Read the Whole Parole File Before the Board Does",
    category: "Rights & Process",
    stage: "parole",
    date: "2026-10-03",
    excerpt: "The Parole Board decides from a folder. Build the portfolio first, learn every document in the file and its date, and get those dates on the transcript."
  },
  {
    slug: "clean-slate-lost-earnings-20-billion-ny",
    title: "A New Report Says Old Records Cost New Yorkers $20.9 Billion a Year. New York Already Promised to Fix Most of It.",
    category: "System",
    stage: "records",
    date: "2026-10-02",
    excerpt: "A national study puts New York's lost earnings from old arrest and conviction records at $20.9 billion a year. Most of it falls on records New York's own laws already cover: arrests sealed under CPL 160.50, and convictions the Clean Slate Act must finish sealing by November 2027."
  },
  {
    slug: "court-ordered-drug-treatment-delay-doccs-ny",
    title: "A Judge Ordered Him Into Drug Treatment. He Waited 506 Days.",
    category: "Rights & Process",
    stage: "sentencing",
    date: "2026-09-25",
    excerpt: "New York caps the reception stop at ten days for a court-ordered drug sentence, and Correction Law 867 says a judicially sentenced person shall promptly commence the program. Michael Matzell waited 506 days and won twice in court. The eligibility rule DOCCS still publishes is the one the Legislature replaced in 2009."
  },
  {
    slug: "three-doors-one-pattern-custody-deaths-ny",
    title: "Three Doors, One Pattern: New York Pays for Deaths in Custody After the Door Closes",
    category: "System",
    stage: "system",
    date: "2026-09-24",
    excerpt: "A 20-year-old's death behind the arraignment door in Queens, a $24 million settlement for Robert Brooks, and a one-hour webinar on housing people instead of holding them. Side by side, they show when New York actually shows up."
  },
  {
    slug: "manhattan-criminal-court-logistics",
    title: "Manhattan Criminal Court: Which Building, Which Train, What to Expect",
    category: "Rights & Process",
    stage: "court",
    date: "2026-09-19",
    excerpt: "Manhattan runs criminal parts out of two buildings four miles apart: 100 Centre Street and the Midtown Community Justice Center on West 54th. Being told the wrong one is how a court date goes wrong before it starts. Plus the subway listing to ignore."
  },
  {
    slug: "staten-island-criminal-court-logistics",
    title: "Staten Island Criminal Court Has No Night Arraignments. Here Is What That Means",
    category: "Rights & Process",
    stage: "court",
    date: "2026-09-19",
    excerpt: "Every other borough arraigns until 11 p.m. or 1 a.m. Staten Island stops at 5 p.m. on weekdays and 1 p.m. on weekends. An evening arrest there means a night in custody, and the 24-hour rule does not change the courthouse hours."
  },
  {
    slug: "brooklyn-criminal-court-logistics",
    title: "Brooklyn Criminal Court: Which Train Actually Goes There, and What to Expect",
    category: "Rights & Process",
    stage: "court",
    date: "2026-09-19",
    excerpt: "Brooklyn Criminal Court is 120 Schermerhorn Street. The court system's own directions tell you to take the M train. The M does not stop there, and the N only runs there late nights. Here is what actually does, plus the hours that matter."
  },
  {
    slug: "eec-parole-board-interview-strategy-ny",
    title: "Two Questions on the Record: How an EEC Actually Holds Up in a New York Parole Interview",
    category: "Rights & Process",
    stage: "parole",
    date: "2026-09-15",
    excerpt: "New York's Earned Eligibility Certificate is supposed to make release the default. One client was denied and told, off the record, that his mother's criminal history made him unsafe for the community. Two short, statute-anchored questions changed what happened at his next interview."
  },
  {
    slug: "queens-car-meetup-riot-unlawful-assembly-ny",
    title: "A Queens Car Meetup Ended in a Ring of Fire. One Driver Now Faces Up to Seven Years",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-09-14",
    excerpt: "A Maspeth car meetup that ended with a ring of fire and a cracked patrol windshield left one driver facing six charges, up to seven years in prison, and no cash bail. Here's what New York's riot and unlawful assembly laws actually require."
  },
  {
    slug: "three-cases-one-pattern",
    title: "Three Cases, One Pattern: What the Clancy Trial Reveals About Who Gets Believed",
    category: "System",
    stage: "system",
    date: "2026-09-12",
    excerpt: "A Massachusetts mistrial, a media investigation into the one Black juror, and New York's parole data describe the same sorting mechanism: whose account of themselves the justice system chooses to believe."
  },
  {
    slug: "parole-board-racial-disparity-release-rates-ny",
    title: "New York's Parole Board Is 33% Less Likely to Release a Person of Color: The Data Behind the Gap",
    category: "Rights & Process",
    stage: "parole",
    date: "2026-09-02",
    excerpt: "A New York University report found the state's parole board releases people of color at a rate 33 percent lower than white applicants, and the gap has widened under Governor Hochul. Here's what the data shows."
  },
  {
    slug: "clean-slate-coalition-implementation-advocacy-gap-ny",
    title: "The Coalition That Won Clean Slate Isn't Publicly Fighting to Finish It",
    category: "System",
    stage: "records",
    date: "2026-09-04",
    excerpt: "The groups that spent four years passing New York's Clean Slate Act have moved their public campaigns to other bills. Here's what their own 2026 priorities say, and what's at stake if implementation pressure doesn't pick back up."
  },
  {
    slug: "clean-slate-sealing-bug-s6492-stuck-in-committee-ny",
    title: "The Bill Fixing Clean Slate's Sealing Bug Has Sat in Committee Since March 2025",
    category: "System",
    stage: "records",
    date: "2026-09-05",
    excerpt: "New York's own court technology division says the Clean Slate Act's sealing language can't process cases with more than one conviction on the same docket. The bill meant to fix it has sat in committee for over a year, while the November 2027 sealing deadline keeps getting closer."
  },
  {
    slug: "second-look-act-ny-resentencing-explained",
    title: "New York's Second Look Act Clears First Committee Vote in 2026",
    category: "Rights & Process",
    stage: "sentencing",
    date: "2026-09-05",
    excerpt: "S158 would let someone who served at least ten years ask a different judge to reduce their sentence. It passed the Senate Codes Committee 9-4 in May 2026, the furthest it's gotten since first introduced in 2021. Here's what the bill actually requires."
  },
  {
    slug: "clean-slate-implementation-funding-gap-ny",
    title: "New York Says It Doesn't Need More Money to Seal Your Clean Slate Record",
    category: "System",
    stage: "records",
    date: "2026-09-04",
    excerpt: "State agencies told lawmakers in 2025 they weren't asking for extra funding or staff to build the Clean Slate sealing system, and the court system hadn't sent DCJS a single record yet. Here's what that testimony means for the wait, and why it's really a jobs and housing question."
  },
  {
    slug: "nyc-office-of-community-safety-mamdani-explained",
    title: "NYC's Office of Community Safety: Mamdani's Campaign Promise Starts Becoming Real",
    category: "System",
    stage: "system",
    date: "2026-09-04",
    excerpt: "Mayor Mamdani ran on sending care, not just police, to mental health crises and gun violence in the neighborhoods hit hardest by both. Six months into the Office of Community Safety, here's the real money and the real response already reaching Black and Brown New Yorkers."
  },
  {
    slug: "clean-slate-act-negotiated-version-recidivism-cost-ny",
    title: "The Clean Slate Act New York Almost Passed vs. the One Hochul Signed",
    category: "System",
    stage: "records",
    date: "2026-09-02",
    excerpt: "Clean Slate wasn't watered down by a backroom amendment. It was negotiated down before it passed, and New York has until 2027 to actually build the system that seals a record. Here's what every year of that gap costs."
  },
  {
    slug: "less-is-more-act-parole-technical-violations-ny",
    title: "New York Led the Nation in Reincarcerating People for Breaking Parole Rules. What Less Is More Actually Changed",
    category: "System",
    stage: "parole",
    date: "2026-09-02",
    excerpt: "In 2018, New York sent thousands of people back to prison for missing a curfew or an appointment, not a new crime. Here's what the Less Is More Act changed, and what the data since shows about whether it worked."
  },
  {
    slug: "jesus-acosta-murder-arrest-process-ny",
    title: "What Happens After a Murder Arrest in New York: The Jesus Acosta Case and the Limits of Diversion",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-09-01",
    excerpt: "Jesus Acosta's arrest and arraignment on murder charges in the Bronx and Brooklyn shows how central booking, arraignment, bail, and parole holds actually work, and why New York's diversion programs don't reach a case like this one."
  },
  {
    slug: "queens-chain-snatching-arrest-process-ny",
    title: "What Happens After an Arrest in NYC: A Queens Chain-Snatching Case Shows the Timeline From Custody to Arraignment",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-08-21",
    excerpt: "A Queens chain-snatching case involving a 16-year-old shows how booking, arraignment, bail, and diversion actually work after an NYC arrest, and where Raise the Age changes the sequence."
  },
  {
    slug: "protect-our-courts-act-ny-explained",
    title: "The Protect Our Courts Act: Why ICE Needs a Judicial Warrant to Arrest You at a NY Courthouse",
    category: "Rights & Process",
    stage: "court",
    date: "2026-08-19",
    excerpt: "New York's Protect Our Courts Act bars civil arrests at state courthouses unless a judge, not an ICE supervisor, signed the warrant. A federal judge upheld the law in November 2025. Here's what it actually covers."
  },
  {
    slug: "medical-parole-terminally-ill-ny",
    title: "Medical Parole in New York: How a Terminally Ill or Debilitated Person Can Actually Get Out",
    category: "Rights & Process",
    stage: "custody",
    date: "2026-08-19",
    excerpt: "New York lets DOCCS and the Parole Board release a terminally ill or severely debilitated incarcerated person under Executive Law 259-r and 259-s. A family member can request it directly, but most requests never make it to a hearing."
  },
  {
    slug: "extreme-risk-protection-order-ny-explained",
    title: "New York Can Take Your Guns Without a Criminal Charge: The Red Flag Law Explained",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-08-15",
    excerpt: "New York's red flag law lets a court order guns removed through a civil case, not a criminal one, often before the person involved has spoken to a lawyer. Here's what CPLR Article 63-A actually allows."
  },
  {
    slug: "motion-to-suppress-evidence-ny-explained",
    title: "Can Evidence Get Thrown Out Before Trial? What a Suppression Hearing in New York Actually Does",
    category: "Rights & Process",
    stage: "pretrial",
    date: "2026-08-15",
    excerpt: "A Mapp, Huntley, or Dunaway motion can get illegally obtained evidence thrown out before a plea is ever discussed. Here's what CPL 710.20 actually lets a defendant challenge."
  },
  {
    slug: "violation-of-parole-executive-law-259-i-ny",
    title: "What Happens If You Violate Parole in New York? Executive Law § 259-i Explained",
    category: "Rights & Process",
    stage: "parole",
    date: "2026-08-14",
    excerpt: "Parole violation runs on a different law than probation violation, with its own hearings, deadlines, and burden of proof. Here's what Executive Law 259-i actually requires before parole can be revoked."
  },
  {
    slug: "cpl-160-50-sealing-favorable-termination-ny",
    title: "Your Case Was Dismissed. Was Your Arrest Record Sealed? CPL 160.50 Explained",
    category: "Access to Justice",
    stage: "records",
    date: "2026-08-14",
    excerpt: "New York automatically seals your arrest record after a dismissal, acquittal, or other favorable result under CPL 160.50, no petition required. Here's what actually gets sealed, and who can still see it."
  },
  {
    slug: "correction-law-article-23-a-employment-ny",
    title: "Can a New York Employer Reject You Because of a Conviction? What Correction Law Article 23-A Actually Requires",
    category: "Access to Justice",
    stage: "records",
    date: "2026-08-13",
    excerpt: "A conviction on a background check is not, by itself, a legal reason to turn someone away from a job in New York. Correction Law Article 23-A requires an individualized analysis first. Here's what the law actually requires, and the factors that decide it."
  },
  {
    slug: "cpl-730-competency-to-stand-trial-ny",
    title: "Found Unfit to Stand Trial in New York? What CPL Article 730 Actually Allows",
    category: "Rights & Process",
    stage: "pretrial",
    date: "2026-08-13",
    excerpt: "A finding of unfit to proceed under CPL Article 730 doesn't end a case, it pauses it. New York can hold someone in psychiatric custody for up to two-thirds of the maximum sentence the top charge carries. Here's how the process actually works."
  },
  {
    slug: "cpl-440-10-motion-to-vacate-conviction-ny",
    title: "Is the Case Really Over Once You're Convicted? What CPL 440.10 Actually Lets You Do in New York",
    category: "Access to Justice",
    stage: "records",
    date: "2026-08-03",
    excerpt: "A conviction isn't always the end of the road. CPL 440.10 lets a New York court vacate a judgment for reasons that never made it onto the record, but it comes with procedural traps that can shut the door for good if you miss them."
  },
  {
    slug: "conditional-discharge-vs-probation-ny",
    title: "Conditional Discharge vs. Probation in New York: What You're Actually Agreeing To",
    category: "Rights & Process",
    stage: "sentencing",
    date: "2026-08-03",
    excerpt: "Both let you avoid prison. Only one puts a probation officer in your life for years. Here's what Penal Law 65.05 and 65.00 actually require, and the question to ask before you agree to either."
  },
  {
    slug: "right-to-testify-grand-jury-cpl-190-50-ny",
    title: "Do You Have the Right to Testify Before the Grand Jury in New York? CPL 190.50 Explained",
    category: "Rights & Process",
    stage: "pretrial",
    date: "2026-08-02",
    excerpt: "There is no constitutional right to testify before a New York grand jury. There is a statutory one, under CPL 190.50, and it disappears fast if nobody files the notice in time."
  },
  {
    slug: "domestic-violence-survivors-justice-act-ny",
    title: "What Is the Domestic Violence Survivors Justice Act in New York? Penal Law 60.12 Explained",
    category: "Restorative Justice",
    stage: "sentencing",
    date: "2026-08-02",
    excerpt: "Penal Law 60.12 lets a judge hand down a lighter sentence when abuse was a significant reason someone ended up charged. In April 2026, New York's highest court ruled a prosecutor can't make you sign away the hearing that proves it."
  },
  {
    slug: "bronx-criminal-court-logistics",
    title: "Bronx Criminal Court: Which Building, Which Train, What to Expect",
    category: "Rights & Process",
    stage: "court",
    date: "2026-08-20",
    excerpt: "\"Bronx Criminal Court\" is two different buildings a block and a half apart, 215 and 265 East 161st Street, and both go by that name. How to find out which one you need before you travel, plus arraignment hours that run to 1:00 a.m. seven days a week."
  },
  {
    slug: "queens-criminal-court-logistics",
    title: "Queens Criminal Court: Getting There, Getting In, and the 11 p.m. Cutoff",
    category: "Rights & Process",
    stage: "court",
    date: "2026-08-20",
    excerpt: "Queens arraignments stop at 11:00 p.m., not 1:00 a.m. like the Bronx, and people assume every borough runs the same hours. Where the Kew Gardens courthouse is, how to get in, and which clerk windows close early."
  },
  {
    slug: "closing-rikers-root-cause-prevention-ny",
    title: "Root-Cause Prevention Is the Part of Closing Rikers Nobody Budgets For",
    category: "System",
    stage: "custody",
    date: "2026-08-20",
    excerpt: "Advocates say closing Rikers means treating housing and mental health needs instead of jailing them. The city already spends $507,000 a year per person there, and 87 percent of them haven't been convicted. Here's what the prevention argument rests on, and where the evidence is thinner than the slogan."
  },
  {
    slug: "fair-chance-for-housing-act-nyc-explained",
    title: "New York City Landlords Can't Screen You Out for a Criminal Record First Anymore: The Fair Chance for Housing Act Explained",
    category: "Access to Justice",
    stage: "records",
    date: "2026-08-14",
    excerpt: "Since January 2025, most NYC landlords can't ask about or run a criminal background check until after a conditional offer, and can only count convictions inside a specific lookback window. Here's what the Fair Chance for Housing Act actually restricts."
  },
  {
    slug: "halt-act-solitary-confinement-suspended-ny",
    title: "New York Suspended Its Own Solitary Confinement Law. Here's What the HALT Act Still Says",
    category: "System",
    stage: "custody",
    date: "2026-08-14",
    excerpt: "New York capped solitary confinement at 15 consecutive days under the HALT Act. In February 2025, the state suspended it anyway, and a court fight over that suspension, Smalls v. Martuscello, is still open."
  },
  {
    slug: "why-rikers-island-should-close-ny",
    title: "Why Rikers Island Should Close, and What Could Actually Replace It",
    category: "System",
    stage: "custody",
    date: "2026-08-13",
    excerpt: "Rikers costs roughly $1,389 a day per person, the borough jails meant to replace it are up to five years behind schedule, and they still won't have enough beds. Here's the closure case, and what already keeps people showing up to court for a fraction of the cost."
  },
  {
    slug: "rikers-detention-plea-leverage-ny",
    title: "How Holding Someone at Rikers Becomes Leverage for a Plea",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-08-13",
    excerpt: "Research reviewed by the Vera Institute found pretrial detention makes people up to 46 percent more likely to plead guilty. Here's how a bed at Rikers turns into bargaining leverage, and what happens to that leverage if the jail population shrinks."
  },
  {
    slug: "right-to-speedy-trial-cpl-30-20-ny",
    title: "What Is Your Right to a Speedy Trial in New York? CPL 30.20 and the Test Courts Actually Use",
    category: "Rights & Process",
    stage: "pretrial",
    date: "2026-08-08",
    excerpt: "New York guarantees a speedy trial under CPL 30.20 and Civil Rights Law 12, but there's no fixed number of days attached to it. Here's the five-factor balancing test courts actually apply, and how it's different from the CPL 30.30 deadline."
  },
  {
    slug: "violation-of-probation-cpl-410-70-ny",
    title: "What Happens If You Violate Probation in New York? CPL 410.70 Explained",
    category: "Rights & Process",
    stage: "parole",
    date: "2026-08-08",
    excerpt: "Probation ends the case, until it doesn't. CPL 410.70 lets a judge revoke probation and resentence you, up to what the original conviction allowed, on a lower burden of proof, with no jury. Here's how the hearing actually works."
  },
  {
    slug: "rikers-island-cost-per-person-ny",
    title: "What Rikers Island Actually Costs, Per Person, Per Year",
    category: "System",
    stage: "custody",
    date: "2026-08-07",
    excerpt: "New York City spent $507,000 per incarcerated person in 2023, and most of the people held at Rikers Island haven't been convicted of anything. Here's what the city's own numbers show."
  },
  {
    slug: "alford-plea-new-york-explained",
    title: "Can You Plead Guilty in New York Without Admitting You Did It? The Alford Plea Explained",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-08-07",
    excerpt: "New York allows a guilty plea without an admission of guilt, called an Alford plea. New York's own courts have ruled it can still be held against you years later, at a parole hearing."
  },
  {
    slug: "cpl-180-80-release-from-custody-ny",
    title: "How Long Can New York Hold You on a Felony Complaint? CPL 180.80's 120-Hour Rule",
    category: "Rights & Process",
    stage: "bail",
    date: "2026-08-07",
    excerpt: "CPL 180.80 says New York must release you on your own recognizance after 120 or 144 hours on a felony complaint with no indictment or hearing. It only works if someone actually applies for it."
  },
  {
    slug: "parole-hearing-preparation-ny",
    title: "A Parole Hearing in New York Can Last Twenty Minutes: How to Actually Prepare for One",
    category: "Rights & Process",
    stage: "parole",
    date: "2026-08-06",
    excerpt: "A NY parole hearing usually runs ten to twenty minutes. Here's what the Board actually evaluates, how to build a release plan that holds up, and what to say and never say in the room."
  },
  {
    slug: "civil-asset-forfeiture-cplr-13a-ny",
    title: "Police Can Take Your Cash Before You're Ever Charged: Civil Asset Forfeiture Under CPLR Article 13-A",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-08-06",
    excerpt: "New York can seize your cash, your car, or your house without a conviction, sometimes without an arrest. Here's what CPLR Article 13-A actually allows, and the exact question to ask if it happens to you."
  },
  {
    slug: "mrta-marijuana-expungement-ny",
    title: "Your Old Marijuana Conviction May Already Be Expunged in New York: What the MRTA Actually Cleared",
    category: "Access to Justice",
    stage: "records",
    date: "2026-08-06",
    excerpt: "New York automatically expunged hundreds of thousands of marijuana convictions under the MRTA, no filing and no fee required. Here's exactly which charges qualify, and what to do if yours doesn't."
  },
  {
    slug: "missed-court-date-bench-warrant-ny",
    title: "What Happens If You Miss a Court Date in New York? Bench Warrants and the 30-Day Window",
    category: "System",
    stage: "court",
    date: "2026-08-03",
    excerpt: "A missed court date and an active bench warrant are not the same emergency. Here's what CPL 530.70 actually authorizes, and the statutory 30-day window that decides whether you're also charged with bail jumping."
  },
  {
    slug: "stop-and-frisk-cpl-140-50-ny",
    title: "Can NYPD Stop and Frisk You Without a Reason? CPL 140.50 and Floyd v. City of New York",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-08-03",
    excerpt: "Reasonable suspicion is a legal standard with an actual definition, not a phrase that excuses any stop. Here's what CPL 140.50 authorizes, what Floyd v. City of New York found NYPD was doing instead, and what to say during a stop."
  },
  {
    slug: "why-innocent-people-plead-guilty-ny",
    title: "Why Do Innocent People Plead Guilty? The Trial Penalty Behind New York's Guilty-Plea Rate",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-08-02",
    excerpt: "Nationally, 97 percent of felony convictions in large urban courts come from a guilty plea, not a trial. Here's the pressure that pushes innocent people into that number, and what New York law does and doesn't do about it."
  },
  {
    slug: "discovery-platform-access-logs-work-product-ny",
    title: "Is the DA Watching When You Open Your Case File? Discovery Platforms and Work Product in NY",
    category: "Rights & Process",
    stage: "pretrial",
    date: "2026-08-02",
    excerpt: "Digital evidence platforms log every time a defense file gets opened. That access log can say more about defense strategy than the DA is supposed to see, and New York's work-product rule under CPL 245.65 was written before anyone thought to ask about it."
  },
  {
    slug: "bail-source-hearing-ny-explained",
    title: "Your Bail Is $100. Why Are You Still in Jail? What a Bail Source Hearing Actually Does",
    category: "Rights & Process",
    stage: "bail",
    date: "2026-08-01",
    excerpt: "A low bail number isn't the same as being free to go. Here's how a bail source hearing under CPL 520.10 can keep someone in jail for a week or two on bail that was never the real barrier, and the exact question to ask about it."
  },
  {
    slug: "cpl-160-59-sealing-vs-expungement-ny",
    title: "Can You Actually Expunge a Criminal Record in New York? What CPL 160.59 Sealing Really Does",
    category: "Access to Justice",
    stage: "records",
    date: "2026-08-01",
    excerpt: "New York expunges only certain marijuana convictions, no matter what that search brings up. Under CPL 160.59, other convictions can be sealed after ten years, but only if you ask, only if it qualifies, and only if the paperwork is filed correctly. Here's what the motion actually requires."
  },
  {
    slug: "project-reset-desk-appearance-ticket-ny",
    title: "What Is Project Reset in New York? How a Desk Appearance Ticket Can Avoid a Criminal Record",
    category: "Restorative Justice",
    stage: "arrest",
    date: "2026-08-01",
    excerpt: "Project Reset lets people arrested in New York City for a low-level misdemeanor avoid prosecution entirely, but only if the person holding the Desk Appearance Ticket finds out about it before the court date. Here's how it actually works, and the exact question to ask."
  },
  {
    slug: "cpl-30-30-speedy-trial-ny-explained",
    title: "How Long Can New York Take You to Trial? CPL 30.30 Speedy Trial Rules Explained",
    category: "Rights & Process",
    stage: "pretrial",
    date: "2026-08-01",
    excerpt: "CPL 30.30 doesn't promise a trial by a deadline. It sets a clock for when prosecutors have to say they're ready. Here's what the clock actually measures, what stops it, and the question to ask your attorney about it."
  },
  {
    slug: "youthful-offender-status-vs-raise-the-age-ny",
    title: "Youthful Offender Status vs. Raise the Age in New York: They're Not the Same Thing",
    category: "System",
    stage: "sentencing",
    date: "2026-07-31",
    excerpt: "Raise the Age decides which court hears a teenager's case. Youthful Offender status under CPL Article 720 decides what happens to the record afterward. Confusing the two costs people a sealed record they were entitled to ask for."
  },
  {
    slug: "judicial-diversion-program-ny-felony-drug-cases",
    title: "What Is Judicial Diversion in New York? Felony Drug Cases and CPL Article 216",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-07-31",
    excerpt: "Judicial diversion under CPL Article 216 lets a judge send an eligible felony drug defendant to treatment instead of prison, even over a prosecutor's objection. Here's who qualifies and the exact question to ask."
  },
  {
    slug: "certificate-of-relief-from-disabilities-ny",
    title: "Certificate of Relief from Disabilities in New York: How to Get Your Rights Back After a Conviction",
    category: "Access to Justice",
    stage: "records",
    date: "2026-07-31",
    excerpt: "A conviction can block a job, a license, even housing, long after the sentence is served. A Certificate of Relief from Disabilities doesn't erase the conviction. It removes the legal barrier anyway. Here's who qualifies and how to ask for one."
  },
  {
    slug: "order-of-protection-criminal-court-ny",
    title: "How a Criminal Court Order of Protection Actually Works in New York",
    category: "Rights & Process",
    stage: "bail",
    date: "2026-07-31",
    excerpt: "An order of protection issued in a criminal case isn't the same thing as one from Family Court, and violating it is its own separate crime. Here's how it gets issued, how long it lasts, and what happens if it's broken."
  },
  {
    slug: "what-is-an-acd-in-new-york",
    title: "What Is an ACD in New York? Adjournment in Contemplation of Dismissal, Explained",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-07-30",
    excerpt: "An ACD isn't a diversion program by name, but it works like one: complete a clean adjournment period and the case is dismissed and sealed. Here's when it applies and why it's not automatic."
  },
  {
    slug: "pleading-guilty-immigration-consequences-ny",
    title: "Will Pleading Guilty Affect Your Immigration Status in New York?",
    category: "Rights & Process",
    stage: "plea",
    date: "2026-07-30",
    excerpt: "New York law requires a judge to read a warning about deportation before a felony plea. It's a formality, not an explanation. Here's what that warning actually means."
  },
  {
    slug: "cost-of-a-criminal-defense-lawyer-ny",
    title: "How Much Does a Criminal Defense Lawyer Actually Cost in New York?",
    category: "Access to Justice",
    stage: "counsel",
    date: "2026-07-30",
    excerpt: "Retainers, flat fees, hourly rates: what actually drives the price of private counsel in New York, and where that leaves you if a full-time attorney isn't in the budget."
  },
  {
    slug: "how-bail-works-in-ny-after-reform",
    title: "How Bail Actually Gets Set in New York After Bail Reform",
    category: "System",
    stage: "bail",
    date: "2026-07-30",
    excerpt: "Bail reform didn't eliminate cash bail, it narrowed it. What changed in 2019, what got added back in 2020 and 2022, and the question to ask about why bail was set the way it was."
  },
  {
    slug: "does-a-conviction-show-on-background-check-ny",
    title: "Does a Conviction Actually Show Up on a Background Check in New York?",
    category: "System",
    stage: "records",
    date: "2026-07-30",
    excerpt: "The direct answer, and how it connects to the Clean Slate Act's sealing timeline, so a job application doesn't feel like a second sentence."
  },
  {
    slug: "quick-answers-just-arrested-ny",
    title: "Quick Answers: Just Been Arrested in New York (FAQ)",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-07-30",
    excerpt: "Direct answers to the questions people actually search in the first hours after an arrest, each linked to the full explanation."
  },
  {
    slug: "the-bet-every-plea-deal-is-making",
    title: "The Bet Every Plea Deal Is Making",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-07-30",
    excerpt: "A plea offer isn't a neutral number. It's a bet that you and your attorney won't take the case to trial. Here's how to tell if that bet is a safe one."
  },
  {
    slug: "the-question-before-you-plead-guilty",
    title: "The Question Before You Plead Guilty",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-07-29",
    excerpt: "Almost every criminal case ends in a guilty plea, not a trial. Here's the pressure that drives that, and the one question that can change the outcome."
  },
  {
    slug: "two-failures-after-a-nys-arrest",
    title: "The Two Failures Nobody Warns You About: Information and Representation After a NY Arrest",
    category: "Access to Justice",
    stage: "system",
    date: "2026-07-27",
    excerpt: "Two things break down at almost the same moment after a New York arrest: nobody explains what's happening, and nobody guarantees someone with the time to fight for you. Start here."
  },
  {
    slug: "right-to-counsel-gap-new-york",
    title: "The Hours Before You Get a Lawyer: New York's Right-to-Counsel Gap",
    category: "Access to Justice",
    stage: "counsel",
    date: "2026-07-27",
    excerpt: "New York guarantees a lawyer at arraignment, not before it. What the Hurrell-Harring settlement actually fixed, and what still happens in the hours before that first court appearance."
  },
  {
    slug: "public-defender-caseload-crisis-ny",
    title: "Why Your Public Defender Might Be Carrying 100+ Cases (And What NY Law Says About It)",
    category: "Access to Justice",
    stage: "counsel",
    date: "2026-07-27",
    excerpt: "New York's own standards cap public defenders at roughly 300 weighted cases a year, and many offices still can't meet that. Here's what the numbers mean, county by county."
  },
  {
    slug: "what-the-system-doesnt-tell-you",
    title: "The Information Nobody Hands You: Court Dates, Discovery, and Diversion You Have to Ask About Yourself",
    category: "Access to Justice",
    stage: "system",
    date: "2026-07-27",
    excerpt: "Discovery reform fixed what evidence prosecutors have to turn over. It didn't fix whether anyone explains it to you. Here's exactly what falls through the cracks."
  },
  {
    slug: "language-access-ny-courts",
    title: "When You Don't Understand the Language of Your Own Case: Interpreters, Literacy, and Access in NY Courts",
    category: "Access to Justice",
    stage: "court",
    date: "2026-07-27",
    excerpt: "About 1.8 million New York City residents have limited English proficiency. The state's court interpreter workforce has shrunk by double digits since 2019."
  },
  {
    slug: "nyc-restorative-justice-funding-2026",
    title: "NYC Put $6.5 Million Into Restorative Justice in 2024. Here's What It Funded",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-07-26",
    excerpt: "16 organizations, real circles for real people: students, domestic violence survivors, people in addiction recovery, teens arrested on gun charges. This isn't theory anymore."
  },
  {
    slug: "just-arrested-what-youre-facing",
    title: "You've Just Been Arrested in New York: What You're Actually Facing, and the Question That Changes Everything",
    category: "Restorative Justice",
    stage: "arrest",
    date: "2026-07-26",
    excerpt: "What the first hours and days after an arrest actually look like, and the one question about restorative justice that has to be asked before a plea, not after."
  },
  {
    slug: "after-an-arrest-in-new-york",
    title: "What Actually Happens After an Arrest in New York State",
    category: "Rights & Process",
    stage: "arrest",
    date: "2026-07-19",
    excerpt: "From the moment of arrest to arraignment, discovery, and sentencing: the full process explained in plain language, so you're not learning these terms for the first time in a courtroom hallway."
  },
  {
    slug: "clean-slate-act-explained",
    title: "The Clean Slate Act: When Does Your NY Record Actually Get Sealed?",
    category: "System",
    stage: "records",
    date: "2026-07-19",
    excerpt: "New York began automatically sealing eligible criminal records in November 2024. Here's the real timeline, the exclusions, and how to find out where your specific record stands."
  },
  {
    slug: "restorative-justice-alternatives",
    title: "Restorative Justice in New York: The Real Alternatives to Incarceration",
    category: "Restorative Justice",
    stage: "plea",
    date: "2026-07-19",
    excerpt: "Beyond the two-camp framing of 'lock them up' or 'let them off easy': victim-offender dialogue, diversion programs, and community-based alternatives actually running in New York right now."
  }
];
