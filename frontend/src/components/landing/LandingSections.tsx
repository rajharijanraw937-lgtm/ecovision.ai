import { Scan, Camera, MapPin, Recycle, BarChart3, BookOpen, Shield } from 'lucide-react'

export function HowItWorks() {
  const steps = [
    { n: '01', title: 'Upload Image', desc: 'Take or upload a photo of a waste item. Supports JPG, PNG, and WEBP.', icon: Scan },
    { n: '02', title: 'AI Classification', desc: 'Our CNN model analyses the image and identifies the waste category with a confidence score.', icon: Shield },
    { n: '03', title: 'Get Guidance', desc: 'Receive step-by-step recycling instructions specific to the detected material type.', icon: Recycle },
    { n: '04', title: 'Find Centres', desc: 'Locate verified recycling facilities near you that accept the detected material.', icon: MapPin },
  ]
  return (
    <section id="how" className="py-16 px-6 bg-white">
      <div className="max-w-5xl mx-auto">
        <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">How EcoVision AI Works</h2>
        <div className="grid md:grid-cols-4 gap-6">{steps.map(({ n, title, desc, icon: Icon }) => (
          <div key={n} className="text-center">
            <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-green-100 mb-4"><Icon size={24} className="text-green-700" /></div>
            <div className="text-xs font-bold text-green-700 mb-1">{n}</div>
            <h3 className="font-semibold text-gray-900 mb-2">{title}</h3>
            <p className="text-sm text-gray-500">{desc}</p>
          </div>
        ))}</div>
      </div>
    </section>
  )
}

export function Features() {
  const features = [
    { icon: Scan, title: 'Image Upload Detection', desc: 'Upload any waste photo for instant AI classification with confidence scoring.' },
    { icon: Camera, title: 'Live Camera Recognition', desc: 'Point your camera at waste for real-time classification using your device camera.' },
    { icon: Recycle, title: 'Smart Recycling Guides', desc: 'Category-specific, step-by-step instructions for over 8 waste categories.' },
    { icon: MapPin, title: 'Recycling Centre Finder', desc: 'Find verified recycling facilities near you using location or city search.' },
    { icon: BarChart3, title: 'Analytics & Tracking', desc: 'View your detection history, trends, and environmental contribution over time.' },
    { icon: BookOpen, title: 'Waste Education', desc: 'Learn about recycling best practices, common mistakes, and take our recycling quiz.' },
  ]
  return (
    <section id="features" className="py-16 px-6 bg-gray-50">
      <div className="max-w-5xl mx-auto">
        <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">Platform Features</h2>
        <div className="grid md:grid-cols-3 gap-6">{features.map(({ icon: Icon, title, desc }) => (
          <div key={title} className="card hover:shadow-md transition-shadow">
            <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center mb-3"><Icon size={20} className="text-green-700" /></div>
            <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
            <p className="text-sm text-gray-500">{desc}</p>
          </div>
        ))}</div>
      </div>
    </section>
  )
}

export function WasteCategories() {
  const cats = [
    { name: 'Plastic', color: '#3B82F6', desc: 'Bottles, containers, packaging' },
    { name: 'Paper', color: '#F59E0B', desc: 'Newspaper, office paper, magazines' },
    { name: 'Metal', color: '#6B7280', desc: 'Aluminium cans, steel containers' },
    { name: 'Glass', color: '#10B981', desc: 'Bottles, jars' },
    { name: 'Cardboard', color: '#D97706', desc: 'Boxes, packaging' },
    { name: 'Organic', color: '#16A34A', desc: 'Food waste, garden materials' },
    { name: 'Textile', color: '#8B5CF6', desc: 'Clothing, fabric items' },
    { name: 'Battery', color: '#DC2626', desc: 'Household batteries and portable battery packs' },
    { name: 'General Waste', color: '#EF4444', desc: 'Mixed or contaminated waste' },
  ]
  return (
    <section className="py-16 px-6 bg-white">
      <div className="max-w-5xl mx-auto">
        <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">Waste Categories Detected</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">{cats.map(c => (
          <div key={c.name} className="p-4 rounded-xl border border-gray-100 hover:shadow-md transition-shadow text-center">
            <div className="w-10 h-10 rounded-full mx-auto mb-2" style={{ backgroundColor: c.color + '22' }}>
              <div className="w-4 h-4 rounded-full mx-auto mt-3" style={{ backgroundColor: c.color }} />
            </div>
            <h4 className="font-semibold text-gray-900 text-sm">{c.name}</h4>
            <p className="text-xs text-gray-400 mt-0.5">{c.desc}</p>
          </div>
        ))}</div>
      </div>
    </section>
  )
}

export function Impact() {
  return (
    <section id="impact" className="py-16 px-6 bg-green-800 text-white">
      <div className="max-w-4xl mx-auto text-center">
        <h2 className="text-3xl font-bold mb-4">Environmental Impact</h2>
        <p className="text-green-200 mb-10">EcoVision AI helps individuals and communities divert waste from landfill by making recycling accessible and accurate.</p>
        <div className="grid md:grid-cols-3 gap-6">
          {[['AI-Powered', 'CNN model trained on labelled waste images for accurate multi-category classification'],
            ['Location-Aware', 'Find recycling centres near you using GPS or city search with real facility data'],
            ['Educationally Sound', 'All recycling guidance is based on established recycling frameworks with source disclosure']].map(([t, d]) => (
            <div key={t} className="bg-green-700/50 rounded-xl p-5"><h3 className="font-semibold mb-2">{t}</h3><p className="text-green-200 text-sm">{d}</p></div>
          ))}
        </div>
      </div>
    </section>
  )
}

export function Contact() {
  return (
    <section id="contact" className="py-16 px-6 bg-gray-50">
      <div className="max-w-2xl mx-auto text-center">
        <h2 className="text-3xl font-bold text-gray-900 mb-4">About This Project</h2>
        <p className="text-gray-600">
          EcoVision AI — AI-Powered Waste Management is an academic group project developed for the M.Sc. Information
          Technology programme. It combines AI-assisted image classification, waste-segregation awareness, recycling
          guidance and environmental impact tracking to help users make informed disposal choices.
        </p>
        <div className="mt-6 text-sm text-gray-600 space-y-1">
          <p><strong>Developed by:</strong> Manas Pandey and Vishwajeet Harijan</p>
          <p><strong>Project Guide:</strong> Mrs. Prajakta Patil</p>
        </div>
      </div>
    </section>
  )
}
