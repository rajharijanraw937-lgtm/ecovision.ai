export interface Topic { id: string; emoji: string; title: string; intro: string; steps: string[]; note?: string }

export const TOPICS: Topic[] = [
  {
    id: 'segregation', emoji: '🗂️', title: 'Waste segregation at home (India)',
    intro: "India's Solid Waste Management Rules, 2016 ask every household to separate waste at source into three streams.",
    steps: [
      'Wet / biodegradable (often the green bin): food scraps, peels, tea leaves, garden waste.',
      'Dry (often the blue bin): paper, cardboard, plastic, metal, glass, cloth — kept clean and dry.',
      'Domestic hazardous (separate bag/box): batteries, CFL/tube lights, medicines, paint cans, sanitary waste (wrapped).',
      'Hand dry recyclables to a kabadiwala or your municipal dry-waste collection; hazardous items to special collection points.',
    ],
    note: 'Bin colours and collection days vary by city — follow your municipal corporation\'s instructions.',
  },
  {
    id: 'compost', emoji: '🌱', title: 'Home composting — step by step',
    intro: 'Composting turns kitchen and garden waste into soil-enriching compost instead of sending it to a landfill.',
    steps: [
      'Choose a container with air holes (a pot, bucket, or khamba composter) and place it in a shaded spot.',
      'Add a base layer of dry "browns": dry leaves, shredded cardboard or sawdust.',
      'Add "greens": vegetable and fruit peels, tea leaves, coffee grounds. Avoid meat, dairy and oily food at home.',
      'Cover each greens layer with browns to control smell and flies.',
      'Keep it as moist as a squeezed sponge and mix every few days to let air in.',
      'When it is dark, crumbly and smells earthy (usually after a few weeks to months), use it in plants.',
    ],
  },
  {
    id: 'ewaste', emoji: '🔌', title: 'E-waste disposal safety',
    intro: 'Electronics and batteries contain hazardous substances and valuable metals. India\'s E-Waste (Management) Rules, 2022 require them to go to authorised channels.',
    steps: [
      'Back up and wipe your data, then remove SIM and memory cards.',
      'Never burn, break open or dump electronics or batteries in household bins.',
      'Tape the terminals of lithium batteries to prevent short circuits and fires.',
      'Use an authorised e-waste collection centre, a brand take-back programme, or a retailer drop-off.',
      'Store damaged or swollen batteries away from heat until you can drop them off.',
    ],
  },
  {
    id: 'plastic', emoji: '🥤', title: 'Plastic pollution awareness',
    intro: 'Plastic that escapes collection can end up in drains, rivers and oceans, where it breaks into microplastics.',
    steps: [
      'Refuse single-use items you do not need: straws, cutlery, extra carry bags.',
      'Carry a cloth bag, steel bottle and lunch box.',
      'Check the resin code: PET (1) and HDPE (2) are the most widely recycled.',
      'Multi-layer packets (chips, biscuits) are hard to recycle — choose larger or refill packs.',
      'Keep plastics clean and dry so they can actually be recycled.',
    ],
  },
  {
    id: 'living', emoji: '🌍', title: 'Sustainable living tips',
    intro: 'Reducing and reusing comes before recycling in the waste hierarchy.',
    steps: [
      'Plan meals and store food well to cut food waste.',
      'Repair clothes, shoes and gadgets before replacing them.',
      'Buy second-hand or borrow items you rarely use.',
      'Choose products with less packaging or recyclable packaging.',
      'Donate usable clothes, books and furniture instead of discarding them.',
    ],
  },
]
