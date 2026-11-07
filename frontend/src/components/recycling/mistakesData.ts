export interface Mistake {
  id: string
  title: string
  emoji: string
  category: string
  problem: string
  correct: string[]
}

export const MISTAKES: Mistake[] = [
  {
    id: 'dirty-plastic', title: 'Putting dirty plastic containers in recycling', emoji: '🥤', category: 'plastic',
    problem: 'Food and drink residue contaminates other recyclables (especially paper), attracts pests and can make a whole batch unsellable to recyclers.',
    correct: ['Empty the container completely', 'Give it a quick rinse with used dish water', 'Let it dry, then put it in the dry-waste / recycling bin'],
  },
  {
    id: 'greasy-cardboard', title: 'Recycling greasy cardboard and pizza boxes', emoji: '🍕', category: 'cardboard',
    problem: 'Oil soaks into cardboard fibres and cannot be washed out in the pulping process, lowering the quality of the recycled paper.',
    correct: ['Tear off clean parts (usually the lid) and recycle them', 'Put oil-soaked parts in wet waste / compost or general waste as your city allows', 'Remove leftover food first'],
  },
  {
    id: 'wet-paper', title: 'Recycling wet or contaminated paper', emoji: '📰', category: 'paper',
    problem: 'Wet, food-stained or tissue paper has weak, short fibres. It can also spoil dry paper stored with it.',
    correct: ['Keep newspapers and paper dry and separate', 'Used tissues, napkins and paper plates go to wet/general waste', 'Sell clean dry paper to a kabadiwala or put it in dry waste'],
  },
  {
    id: 'plastic-bags', title: 'Plastic bags in the wrong bin', emoji: '🛍️', category: 'plastic',
    problem: 'Thin plastic bags and films wrap around sorting machines and jam them. Recyclables tied inside a bag are often not opened and get rejected.',
    correct: ['Put recyclables in the bin loose, not tied in a plastic bag', 'Collect clean, dry plastic bags together and give them to a collection point or recycler that accepts film', 'Switch to a reusable cloth bag'],
  },
  {
    id: 'batteries', title: 'Throwing batteries in household bins', emoji: '🔋', category: 'battery',
    problem: 'Lithium-ion batteries can be crushed in garbage trucks and catch fire. Batteries also contain metals that should not go to landfill.',
    correct: ['Never put batteries in wet, dry or general waste', 'Tape the terminals of lithium batteries', 'Take them to a battery or e-waste collection point or return them to the dealer'],
  },
  {
    id: 'mixing-wet-dry', title: 'Mixing wet (organic) and dry waste', emoji: '🥬', category: 'organic',
    problem: 'Food waste makes paper, cardboard and plastic dirty and wet so they cannot be recycled, and mixed waste is harder to compost.',
    correct: ['Keep separate bins: wet (food, peels) and dry (paper, plastic, metal, glass)', 'Keep a third small box for domestic hazardous waste (batteries, bulbs, medicines)', 'Compost wet waste at home or give it to municipal wet-waste collection'],
  },
  {
    id: 'broken-glass', title: 'Loose broken glass mixed with bottles', emoji: '🍾', category: 'glass',
    problem: 'Loose broken glass injures waste workers. Window glass, mirrors and ovenware are a different kind of glass and contaminate bottle recycling.',
    correct: ['Wrap broken glass in newspaper and label it "glass"', 'Recycle only bottles and jars with glass recycling', 'Mirrors, window glass and ovenware go to general waste or a special collection'],
  },
  {
    id: 'ewaste-general', title: 'Throwing e-waste in the general bin', emoji: '📱', category: 'e_waste',
    problem: 'Electronics contain hazardous substances and valuable metals. Dumped e-waste can leak harmful chemicals.',
    correct: ['Delete your data first', 'Give old phones, chargers and gadgets to an authorised e-waste collection centre or a brand take-back programme', 'Do not burn or break open electronics'],
  },
  {
    id: 'wishcycling', title: '"Wish-cycling" — recycling things just in case', emoji: '🤞', category: 'trash',
    problem: 'Putting non-recyclable items in the recycling bin "just in case" contaminates good material and increases sorting costs.',
    correct: ['If you are not sure, check the Recycling Guide or search the item', 'Multi-layer packets (chips, biscuits) are usually not recyclable in normal streams', 'When in doubt, keep it out of the recycling bin'],
  },
]
