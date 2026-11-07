import { Link } from 'react-router-dom'
import { Leaf, Scan, Shield, ChevronRight } from 'lucide-react'
import { HowItWorks, Features, WasteCategories, Impact, Contact } from '../components/landing/LandingSections'

function Nav() {
  return (
    <nav className="sticky top-0 z-50 bg-white/95 backdrop-blur border-b border-gray-100 px-6 py-3">
      <div className="max-w-6xl mx-auto flex items-center justify-between">
        <div className="flex items-center gap-2 text-green-800"><Leaf size={22} /><span className="font-bold text-lg">EcoVision AI</span></div>
        <div className="hidden md:flex items-center gap-6 text-sm font-medium text-gray-600">
          <a href="#how" className="hover:text-green-700">How it Works</a>
          <a href="#features" className="hover:text-green-700">Features</a>
          <a href="#impact" className="hover:text-green-700">Impact</a>
          <a href="#contact" className="hover:text-green-700">Contact</a>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="text-sm font-semibold text-green-700 hover:underline">Sign In</Link>
          <Link to="/register" className="btn-primary text-sm py-2 px-4">Get Started</Link>
        </div>
      </div>
    </nav>
  )
}

function Hero() {
  return (
    <section className="bg-[url(/landing-bg.jpg)] bg-cover bg-bottom bg-no-repeat py-20 px-6 text-center">
      <div className="max-w-4xl mx-auto">
        <div className="inline-flex items-center gap-2 bg-green-100 text-green-800 px-4 py-2 rounded-full text-sm font-medium mb-6"><Leaf size={16} />AI-Powered Waste Intelligence</div>
        <h1 className="text-5xl font-extrabold text-gray-900 mb-6 leading-tight">Smart Waste Detection &<br /><span className="text-green-700">Recycling Guidance</span></h1>
        <p className="text-lg text-gray-600 mb-8 max-w-2xl mx-auto">Upload an image of any waste item. Our AI identifies the material and provides accurate, category-specific recycling instructions. Find nearby recycling centres and track your environmental contribution.</p>
        <div className="flex justify-center gap-4 flex-wrap">
          <Link to="/login" className="btn-primary text-base py-3 px-8">Start Detecting Waste <ChevronRight size={18} /></Link>
          <Link to="/login" className="btn-secondary text-base py-3 px-8">Sign In</Link>
        </div>
        <div className="mt-12 grid md:grid-cols-3 gap-6 text-left max-w-3xl mx-auto">
          {[
            { icon: Scan, title: 'Upload & Detect', desc: 'Point camera or upload a photo for instant AI waste classification.' },
            { icon: Shield, title: 'Accurate Guidance', desc: 'Get step-by-step recycling instructions based on detected category.' },
            { icon: Leaf, title: 'Track Impact', desc: 'Log your recycling and monitor your environmental contribution.' },
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="bg-white/80 rounded-xl p-4 shadow-sm border border-gray-100">
              <Icon size={20} className="text-green-700 mb-2" />
              <h3 className="font-semibold text-gray-900 text-sm mb-1">{title}</h3>
              <p className="text-xs text-gray-500">{desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      <Nav />
      <Hero />
      <HowItWorks />
      <Features />
      <WasteCategories />
      <Impact />
      <Contact />
      <footer className="bg-green-900 text-green-200 text-center py-6 text-sm">
        © 2024 EcoVision AI – Smart Waste Detection & Recycling Guidance. Academic project – MIT Information Technology.
      </footer>
    </div>
  )
}
