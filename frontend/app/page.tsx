"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  Waves, ScanEye, MapPin, FileBarChart, Cpu, Sparkles, ArrowRight,
  Github, Twitter, Linkedin,
} from "lucide-react";

const FEATURES = [
  {
    icon: ScanEye,
    title: "Real-Time Debris Detection",
    desc: "Vision Transformer-based computer vision identifies plastic, metal, glass, and rubber debris frame-by-frame with confidence scoring.",
  },
  {
    icon: Cpu,
    title: "Underwater Enhancement",
    desc: "CLAHE, gamma correction, and white-balance pipelines counteract turbidity and color cast before detection runs.",
  },
  {
    icon: MapPin,
    title: "GPS Hotspot Mapping",
    desc: "Every detection is geotagged, clustered into pollution hotspots, and rendered as an interactive heatmap.",
  },
  {
    icon: FileBarChart,
    title: "Automated Reporting",
    desc: "One click generates a mission-ready PDF: severity scores, charts, cleanup priority, and executive summary.",
  },
];

const STATS = [
  { value: "94.2%", label: "Detection mAP@0.5" },
  { value: "24+", label: "FPS on GPU inference" },
  { value: "6", label: "Debris material classes" },
  { value: "100%", label: "Reproducible reporting" },
];

const TESTIMONIALS = [
  {
    quote: "MarineGuard turned three weeks of manual video review into an overnight batch job for our reef survey team.",
    name: "Dr. Elena Marsh",
    role: "Marine Conservation Lead, Blue Horizon Trust",
  },
  {
    quote: "The severity scoring gave us an objective way to prioritize which sites needed cleanup crews first.",
    name: "Rahul Nair",
    role: "ROV Operations, Coastal Cleanup Coalition",
  },
];

export default function LandingPage() {
  return (
    <div className="relative min-h-screen overflow-hidden bg-depth-gradient text-slate-100">
      {/* Ambient animated background blobs */}
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        <div className="absolute -left-32 top-10 h-96 w-96 animate-drift rounded-full bg-current-500/10 blur-3xl" />
        <div className="absolute right-0 top-1/3 h-[28rem] w-[28rem] animate-drift rounded-full bg-bioluminescent-500/10 blur-3xl [animation-delay:4s]" />
        <div className="absolute bottom-0 left-1/4 h-80 w-80 animate-drift rounded-full bg-coral-500/5 blur-3xl [animation-delay:8s]" />
      </div>

      <Nav />

      {/* Hero */}
      <section className="relative mx-auto flex max-w-6xl flex-col items-center px-6 pt-28 text-center">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-panel mb-6 inline-flex items-center gap-2 rounded-full px-4 py-1.5 text-xs font-medium text-current-400"
        >
          <Sparkles className="h-3.5 w-3.5" /> AI-powered marine debris intelligence
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="font-display text-5xl font-bold leading-tight tracking-tight sm:text-6xl md:text-7xl"
        >
          See what&apos;s polluting
          <br />
          <span className="gradient-text">our oceans, in real time.</span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mt-6 max-w-2xl text-lg text-slate-400"
        >
          MarineGuard AI turns raw ROV and diver footage into detected debris, pollution severity scores,
          GPS hotspot maps, and cleanup-ready reports — automatically.
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="mt-10 flex flex-col gap-4 sm:flex-row"
        >
          <Link
            href="/register"
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-current-500 to-bioluminescent-500 px-7 py-3.5 font-semibold text-abyss-950 shadow-glow transition-transform hover:scale-[1.02]"
          >
            Start monitoring <ArrowRight className="h-4 w-4" />
          </Link>
          <Link
            href="/login"
            className="glass-panel inline-flex items-center justify-center rounded-xl px-7 py-3.5 font-medium text-slate-200 hover:bg-white/10"
          >
            Sign in
          </Link>
        </motion.div>

        {/* Signature visual: layered "depth" bounding-box illustration */}
        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.4, duration: 0.6 }}
          className="glass-panel-strong relative mt-16 aspect-video w-full max-w-4xl overflow-hidden rounded-3xl"
        >
          <div className="absolute inset-0 bg-gradient-to-b from-current-900/40 via-abyss-800 to-abyss-950" />
          <div className="grain-overlay" />
          {/* Simulated detection overlay */}
          {[
            { top: "22%", left: "15%", w: "18%", h: "22%", label: "plastic 0.91" },
            { top: "55%", left: "58%", w: "14%", h: "18%", label: "metal 0.77" },
            { top: "38%", left: "72%", w: "12%", h: "14%", label: "fabric 0.68" },
          ].map((box, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.8 + i * 0.2 }}
              className="absolute rounded-md border-2 border-current-400/80"
              style={{ top: box.top, left: box.left, width: box.w, height: box.h }}
            >
              <span className="absolute -top-6 left-0 rounded bg-current-400 px-1.5 py-0.5 text-[10px] font-semibold text-abyss-950">
                {box.label}
              </span>
            </motion.div>
          ))}
          <div className="absolute bottom-5 left-5 flex items-center gap-2 text-xs text-slate-400">
            <span className="h-2 w-2 animate-pulse-slow rounded-full bg-bioluminescent-400" />
            Live detection preview — 24.6 FPS
          </div>
        </motion.div>
      </section>

      {/* Stats */}
      <section className="mx-auto mt-28 max-w-6xl px-6">
        <div className="grid grid-cols-2 gap-6 md:grid-cols-4">
          {STATS.map((s) => (
            <div key={s.label} className="glass-panel rounded-2xl p-6 text-center">
              <p className="font-display text-3xl font-bold text-current-400">{s.value}</p>
              <p className="mt-1 text-xs text-slate-500">{s.label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="mx-auto mt-28 max-w-6xl px-6">
        <div className="mb-12 text-center">
          <h2 className="font-display text-3xl font-bold sm:text-4xl">A full pipeline, not a point solution</h2>
          <p className="mt-3 text-slate-400">From raw footage to a cleanup crew&apos;s dispatch order.</p>
        </div>
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map((f) => (
            <div key={f.title} className="glass-panel rounded-2xl p-6 transition-transform hover:-translate-y-1">
              <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-current-500/15">
                <f.icon className="h-5 w-5 text-current-400" />
              </div>
              <h3 className="font-display text-base font-semibold text-slate-100">{f.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-400">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Testimonials */}
      <section className="mx-auto mt-28 max-w-6xl px-6">
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {TESTIMONIALS.map((t) => (
            <div key={t.name} className="glass-panel rounded-2xl p-8">
              <p className="font-display text-lg leading-relaxed text-slate-100">&ldquo;{t.quote}&rdquo;</p>
              <div className="mt-5">
                <p className="text-sm font-semibold text-current-400">{t.name}</p>
                <p className="text-xs text-slate-500">{t.role}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Research section */}
      <section className="mx-auto mt-28 max-w-4xl px-6 text-center">
        <div className="glass-panel-strong rounded-3xl p-10">
          <h2 className="font-display text-2xl font-bold sm:text-3xl">Built on marine debris research</h2>
          <p className="mx-auto mt-4 max-w-2xl text-slate-400">
            The detection backbone is trained on annotated underwater debris datasets spanning coral reefs,
            open water, and coastal sediment, tuned specifically for the color cast and turbidity conditions
            common in ROV and diver-captured footage.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="mx-auto mt-24 max-w-6xl border-t border-white/5 px-6 py-10">
        <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
          <div className="flex items-center gap-2">
            <Waves className="h-5 w-5 text-current-400" />
            <span className="font-display font-semibold">MarineGuard AI</span>
          </div>
          <p className="text-xs text-slate-500">© {new Date().getFullYear()} MarineGuard AI. Built for cleaner oceans.</p>
          <div className="flex gap-4 text-slate-500">
            <Github className="h-4 w-4 hover:text-current-400" />
            <Twitter className="h-4 w-4 hover:text-current-400" />
            <Linkedin className="h-4 w-4 hover:text-current-400" />
          </div>
        </div>
      </footer>
    </div>
  );
}

function Nav() {
  return (
    <header className="relative z-10 mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
      <div className="flex items-center gap-2.5">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-current-400 to-bioluminescent-500">
          <Waves className="h-5 w-5 text-abyss-950" strokeWidth={2.5} />
        </div>
        <span className="font-display text-lg font-bold">MarineGuard</span>
      </div>
      <div className="flex items-center gap-3">
        <Link href="/login" className="text-sm font-medium text-slate-300 hover:text-white">
          Sign in
        </Link>
        <Link
          href="/register"
          className="rounded-lg bg-white/10 px-4 py-2 text-sm font-medium text-white hover:bg-white/15"
        >
          Get started
        </Link>
      </div>
    </header>
  );
}
