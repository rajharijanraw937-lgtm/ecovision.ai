import { Recycle } from 'lucide-react'

/** Decorative login background (leaves, city, turbines, hills, recycling bin). Pure SVG, hidden from screen readers. */
const Leaf = ({ x, y, r, s = 1, c = '#22c55e' }: { x: number; y: number; r: number; s?: number; c?: string }) => (
  <path transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`} d="M0 0 C 30 -40 90 -40 120 0 C 90 40 30 40 0 0Z" fill={c} />
)
const Turbine = ({ x, h }: { x: number; h: number }) => (
  <g fill="#6ee7b7" stroke="#6ee7b7" strokeLinecap="round">
    <line x1={x} y1={560} x2={x} y2={560 - h} strokeWidth="5" />
    <g style={{ transformOrigin: `${x}px ${560 - h}px`, animation: 'spin 10s linear infinite' }} strokeWidth="5">
      <line x1={x} y1={560 - h} x2={x} y2={500 - h} /><line x1={x} y1={560 - h} x2={x + 52} y2={590 - h} /><line x1={x} y1={560 - h} x2={x - 52} y2={590 - h} />
    </g>
  </g>
)
const Tree = ({ x, y, s = 1 }: { x: number; y: number; s?: number }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}><rect x="-2" y="8" width="4" height="22" fill="#15803d" /><ellipse cx="0" cy="0" rx="13" ry="20" fill="#4ade80" /></g>
)

export default function EcoScene() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden">
      <svg className="absolute inset-0 w-full h-full" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMax slice">
        <g opacity=".55">{[[110, 560, 60, 180], [175, 520, 45, 220], [230, 590, 50, 150], [290, 550, 40, 190], [340, 600, 50, 140]].map(([x, y, w, h]) => (
          <rect key={x} x={x} y={y + 160 - h} width={w} height={h} fill="#86efac" />))}</g>
        <Turbine x={1250} h={170} /><Turbine x={1340} h={240} />
        <path d="M0 700 C 260 620 520 650 760 720 S 1200 640 1440 680 V900 H0Z" fill="#bbf7d0" />
        <path d="M0 780 C 300 720 600 760 900 800 S 1300 740 1440 770 V900 H0Z" fill="#86efac" />
        <path d="M0 850 C 400 800 800 860 1440 820 V900 H0Z" fill="#4ade80" />
        <Tree x={250} y={720} /><Tree x={330} y={735} s={0.8} /><Tree x={1180} y={700} /><Tree x={1400} y={650} s={1.2} />
        <Leaf x={-20} y={60} r={20} s={1.3} /><Leaf x={40} y={-10} r={60} s={1.1} c="#16a34a" /><Leaf x={120} y={20} r={80} /><Leaf x={-10} y={220} r={40} s={0.9} c="#16a34a" />
        <Leaf x={230} y={-20} r={100} s={1.1} c="#4ade80" />
      </svg>
      <div className="absolute bottom-[6%] right-[5%] hidden md:flex items-center justify-center w-36 h-44 rounded-b-2xl rounded-t-md bg-gradient-to-b from-green-500 to-green-700 shadow-xl">
        <span className="absolute -top-3 inset-x-[-8px] h-5 rounded-md bg-lime-400" /><Recycle className="text-white" size={64} strokeWidth={2.5} />
      </div>
    </div>
  )
}
