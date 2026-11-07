export const MATERIALS = ['plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'trash']

export const METHODS: Record<string, string> = {
  recycling_centre: 'Recycling centre', scrap_dealer: 'Scrap dealer / kabadiwala', municipal_collection: 'Municipal collection',
  drop_off_bin: 'Drop-off bin', composted: 'Composted', reused: 'Reused / donated', other: 'Other',
}

/** Bin guidance per India's Solid Waste Management Rules 2016 (three streams: wet, dry, domestic hazardous).
 * Colours follow the common Swachh Bharat scheme; municipalities can differ, which the UI says. */
export const BINS: Record<string, { bin: string; cls: string; note: string }> = {
  organic: { bin: 'Green bin — wet / biodegradable waste', cls: 'bg-green-600', note: 'Or compost it at home.' },
  plastic: { bin: 'Blue bin — dry waste', cls: 'bg-blue-600', note: 'Rinse and dry first; clean plastic can be sold to a kabadiwala.' },
  paper: { bin: 'Blue bin — dry waste', cls: 'bg-blue-600', note: 'Keep it dry; soiled paper goes to wet waste.' },
  cardboard: { bin: 'Blue bin — dry waste', cls: 'bg-blue-600', note: 'Flatten boxes; kabadiwalas usually buy clean cardboard.' },
  metal: { bin: 'Blue bin — dry waste', cls: 'bg-blue-600', note: 'Scrap dealers usually buy metal.' },
  glass: { bin: 'Blue bin — dry waste', cls: 'bg-blue-600', note: 'Wrap broken glass in paper and label it.' },
  textile: { bin: 'Blue bin — dry waste', cls: 'bg-blue-600', note: 'Wearable clothes: donate instead.' },
  rubber: { bin: 'Blue bin — dry waste', cls: 'bg-blue-600', note: 'Tyres go to tyre dealers or recyclers.' },
  battery: { bin: 'Domestic hazardous waste — never the household bin', cls: 'bg-red-600', note: 'Hand over at an e-waste or battery collection point.' },
  trash: { bin: 'Reject / non-recyclable dry waste', cls: 'bg-gray-700', note: 'Follow your municipality\'s instructions for reject waste.' },
}

export const errText = (e: unknown, f: string) => (e as { response?: { data?: { message?: string } } })?.response?.data?.message || f
export const thisMonth = () => new Date().toISOString().slice(0, 7)
