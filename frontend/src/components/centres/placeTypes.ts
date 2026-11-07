export interface Place {
  id: string; name: string; name_missing?: boolean; lat: number; lon: number; distance_km: number
  address: string | null; phone: string | null; opening_hours: string | null; website: string | null
  accepted_materials: string[]; facility_type: string; osm_url?: string | null; source: string; verified: boolean
  rating?: number | null; rating_count?: number | null
}

export const FILTERS = [
  { key: 'all', label: 'All recycling centres' },
  { key: 'scrap', label: 'Scrap dealers / Kabadiwala' },
  { key: 'ewaste', label: 'E-waste centres' },
  { key: 'plastic', label: 'Plastic' },
  { key: 'paper', label: 'Paper' },
  { key: 'metal', label: 'Metal' },
  { key: 'glass', label: 'Glass' },
  { key: 'collection', label: 'Waste collection' },
] as const
export type FilterKey = (typeof FILTERS)[number]['key']

/** Detected AI category -> best facility filter, plus an honest hint. */
export const MATERIAL_MAP: Record<string, { filter: FilterKey; label: string; hint?: string }> = {
  battery: { filter: 'ewaste', label: 'Battery', hint: 'Batteries must go to a battery or e-waste collection point — never household bins.' },
  e_waste: { filter: 'ewaste', label: 'E-waste' },
  plastic: { filter: 'plastic', label: 'Plastic' },
  paper: { filter: 'paper', label: 'Paper' },
  cardboard: { filter: 'paper', label: 'Cardboard', hint: 'Kabadiwalas usually buy clean, dry cardboard.' },
  metal: { filter: 'metal', label: 'Metal', hint: 'Scrap dealers usually buy metal; try the "Scrap dealers" filter too.' },
  glass: { filter: 'glass', label: 'Glass' },
  textile: { filter: 'all', label: 'Textile', hint: 'Wearable clothes can be donated to charities or clothing bins.' },
  organic: { filter: 'collection', label: 'Organic waste', hint: 'Compost at home or use municipal wet-waste collection.' },
  trash: { filter: 'collection', label: 'General waste' },
  rubber: { filter: 'scrap', label: 'Rubber', hint: 'Tyres and tubes go to tyre dealers, puncture shops or tyre recyclers; some kabadiwalas buy them too.' },
}

export const TYPE_LABEL: Record<string, string> = {
  scrap: 'Scrap dealer', ewaste: 'E-waste', battery: 'Battery collection', collection: 'Waste collection',
  recycling: 'Recycling centre', centre: 'Recycling centre', container: 'Recycling container',
}

export const directionsUrl = (p: Place) => `https://www.google.com/maps/dir/?api=1&destination=${p.lat},${p.lon}`
