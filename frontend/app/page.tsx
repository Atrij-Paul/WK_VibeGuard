"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import {
  Shield,
  Zap,
  Eye,
  GitBranch,
  BarChart3,
  FileCheck,
  ArrowRight,
  Sparkles,
  Lock,
  Globe,
} from "lucide-react";

const features = [
  {
    icon: Shield,
    title: "Deterministic Scanning",
    desc: "Rule-based detection of critical infrastructure vulnerabilities with 99% confidence.",
  },
  {
    icon: Sparkles,
    title: "AI Contextual Reasoning",
    desc: "Gemini-powered analysis that explains why configurations are dangerous and how to fix them.",
  },
  {
    icon: GitBranch,
    title: "Attack Chain Correlation",
    desc: "Automatically correlates findings into exploit paths showing real-world attack progression.",
  },
  {
    icon: BarChart3,
    title: "Posture Scoring",
    desc: "Enterprise security posture metrics with severity, confidence, and attack surface scoring.",
  },
  {
    icon: FileCheck,
    title: "Compliance Mapping",
    desc: "Map findings to CIS Benchmarks, NIST, and SOC2 standards for governance visibility.",
  },
  {
    icon: Eye,
    title: "Executive Reporting",
    desc: "Boardroom-ready summaries with business impact analysis and remediation guidance.",
  },
];

const stats = [
  { value: "9+", label: "Detection Rules" },
  { value: "3", label: "Compliance Frameworks" },
  { value: "5", label: "Attack Chain Patterns" },
  { value: "99%", label: "Detection Confidence" },
];

export default function HomePage() {
  return (
    <div className="min-h-screen gradient-hero">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 glass">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-3 group">
            <div className="w-10 h-10 rounded-xl gradient-purple flex items-center justify-center shadow-lg group-hover:shadow-xl transition-shadow">
              <Shield className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="text-xl font-bold text-[#1e1b4b] tracking-tight">
                VibeGuard
              </span>
              <span className="text-xs text-[#7c3aed] font-semibold ml-1">
                AI
              </span>
            </div>
          </Link>
          <Link
            href="/dashboard"
            className="px-6 py-2.5 rounded-full gradient-purple text-white text-sm font-semibold hover:opacity-90 transition-opacity shadow-lg hover:shadow-xl flex items-center gap-2"
          >
            Launch Scanner
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-6">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            className="text-center max-w-4xl mx-auto"
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.2, duration: 0.5 }}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#ede9fe] text-[#7c3aed] text-sm font-medium mb-8"
            >
              <Sparkles className="w-4 h-4" />
              AI-Powered Infrastructure Security
            </motion.div>

            <h1 className="text-5xl md:text-7xl font-extrabold text-[#1e1b4b] leading-tight tracking-tight mb-6">
              Secure Your Cloud
              <br />
              <span className="bg-clip-text text-transparent bg-gradient-to-r from-[#7c3aed] to-[#a78bfa]">
                Infrastructure
              </span>
            </h1>

            <p className="text-lg md:text-xl text-[#6b7280] max-w-2xl mx-auto mb-10 leading-relaxed">
              Enterprise-grade Terraform security analysis powered by
              deterministic scanning and AI contextual reasoning. Detect
              vulnerabilities, correlate attack chains, and ensure compliance —
              all in one platform.
            </p>

            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                href="/dashboard"
                className="px-8 py-4 rounded-2xl gradient-purple text-white font-semibold text-lg hover:opacity-90 transition-all shadow-xl hover:shadow-2xl flex items-center justify-center gap-3 pulse-glow"
              >
                <Shield className="w-5 h-5" />
                Start Security Audit
                <ArrowRight className="w-5 h-5" />
              </Link>
            </div>
          </motion.div>

          {/* Stats Bar */}
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6, duration: 0.8 }}
            className="mt-20 max-w-3xl mx-auto"
          >
            <div className="glass rounded-2xl p-6 grid grid-cols-2 md:grid-cols-4 gap-6">
              {stats.map((stat, i) => (
                <motion.div
                  key={stat.label}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.8 + i * 0.1 }}
                  className="text-center"
                >
                  <div className="text-3xl font-extrabold text-[#7c3aed]">
                    {stat.value}
                  </div>
                  <div className="text-sm text-[#6b7280] mt-1">
                    {stat.label}
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* Architecture Flow */}
      <section className="py-16 px-6">
        <div className="max-w-5xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="text-center mb-12"
          >
            <h2 className="text-3xl font-bold text-[#1e1b4b] mb-4">
              Grounded AI Architecture
            </h2>
            <p className="text-[#6b7280] max-w-2xl mx-auto">
              Deterministic detection first. AI reasoning second. No
              hallucinations. No guesswork.
            </p>
          </motion.div>

          <div className="flex flex-wrap justify-center gap-3 md:gap-4 items-center">
            {[
              { icon: Globe, label: "Terraform Upload" },
              { icon: FileCheck, label: "Parse & Extract" },
              { icon: Shield, label: "Rule Detection" },
              { icon: Sparkles, label: "AI Reasoning" },
              { icon: GitBranch, label: "Attack Chains" },
              { icon: BarChart3, label: "Posture Score" },
              { icon: Lock, label: "Compliance Map" },
            ].map((step, i) => (
              <motion.div
                key={step.label}
                initial={{ opacity: 0, scale: 0.8 }}
                whileInView={{ opacity: 1, scale: 1 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
                className="flex items-center gap-2"
              >
                <div className="flex flex-col items-center gap-2 px-4 py-3 rounded-xl glass-purple hover:bg-[#ede9fe] transition-colors">
                  <step.icon className="w-5 h-5 text-[#7c3aed]" />
                  <span className="text-xs font-medium text-[#4c1d95] whitespace-nowrap">
                    {step.label}
                  </span>
                </div>
                {i < 6 && (
                  <ArrowRight className="w-4 h-4 text-[#c4b5fd] hidden md:block" />
                )}
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-20 px-6">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="text-3xl font-bold text-[#1e1b4b] mb-4">
              Enterprise Security Intelligence
            </h2>
            <p className="text-[#6b7280] max-w-2xl mx-auto">
              Every capability designed for enterprise cloud governance teams.
            </p>
          </motion.div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, i) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1, duration: 0.5 }}
                className="p-6 rounded-2xl gradient-card border border-[#e5e0db] hover:border-[#c4b5fd] transition-all hover:shadow-lg group"
              >
                <div className="w-12 h-12 rounded-xl bg-[#ede9fe] flex items-center justify-center mb-4 group-hover:bg-[#7c3aed] transition-colors">
                  <feature.icon className="w-6 h-6 text-[#7c3aed] group-hover:text-white transition-colors" />
                </div>
                <h3 className="text-lg font-semibold text-[#1e1b4b] mb-2">
                  {feature.title}
                </h3>
                <p className="text-sm text-[#6b7280] leading-relaxed">
                  {feature.desc}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-6">
        <div className="max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="rounded-3xl gradient-purple p-12 text-center relative overflow-hidden"
          >
            <div className="absolute inset-0 opacity-10">
              <div className="absolute top-10 left-10 w-40 h-40 rounded-full bg-white/20 blur-3xl" />
              <div className="absolute bottom-10 right-10 w-60 h-60 rounded-full bg-white/10 blur-3xl" />
            </div>
            <div className="relative z-10">
              <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
                Ready to Secure Your Infrastructure?
              </h2>
              <p className="text-white/80 text-lg mb-8 max-w-xl mx-auto">
                Upload your Terraform files and get instant security analysis
                with AI-powered insights.
              </p>
              <Link
                href="/dashboard"
                className="inline-flex items-center gap-3 px-8 py-4 rounded-2xl bg-white text-[#7c3aed] font-semibold text-lg hover:bg-white/90 transition-all shadow-xl"
              >
                <Zap className="w-5 h-5" />
                Launch VibeGuard Dashboard
                <ArrowRight className="w-5 h-5" />
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-6 border-t border-[#e5e0db]">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <Shield className="w-5 h-5 text-[#7c3aed]" />
            <span className="font-semibold text-[#1e1b4b]">VibeGuard AI</span>
            <span className="text-sm text-[#6b7280]">
              — Enterprise Infrastructure Security
            </span>
          </div>
          <span className="text-sm text-[#6b7280]">
            Built with deterministic scanning + AI reasoning
          </span>
        </div>
      </footer>
    </div>
  );
}
