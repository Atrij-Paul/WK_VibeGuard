"use client";

import { useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";
import {
  Shield,
  Upload,
  FileText,
  AlertTriangle,
  CheckCircle,
  Loader2,
  ArrowLeft,
} from "lucide-react";
import DashboardView from "@/components/DashboardView";

type ScanResult = {
  scan_id: string;
  filename: string;
  timestamp: string;
  resource_count: number;
  findings: any[];
  finding_count: number;
  posture: any;
  compliance: any;
  correlation: any;
  ai_summary: any;
};

export default function DashboardPage() {
  const [scanResult, setScanResult] = useState<ScanResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [uploadedFileName, setUploadedFileName] = useState<string>("");

  const handleScan = useCallback(async (file: File) => {
    setLoading(true);
    setError(null);
    setUploadedFileName(file.name);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/api/scan", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Scan failed (${res.status})`);
      }

      const data = await res.json();
      setScanResult(data);
    } catch (err: any) {
      setError(err.message || "Failed to connect to VibeGuard backend");
    } finally {
      setLoading(false);
    }
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragActive(false);
      const file = e.dataTransfer.files[0];
      if (file && file.name.endsWith(".tf")) {
        handleScan(file);
      } else {
        setError("Please upload a .tf file");
      }
    },
    [handleScan]
  );

  const handleFileInput = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) handleScan(file);
    },
    [handleScan]
  );

  const resetScan = () => {
    setScanResult(null);
    setError(null);
    setUploadedFileName("");
  };

  return (
    <div className="min-h-screen bg-[#faf7f2]">
      {/* Top Navigation */}
      <nav className="sticky top-0 z-50 glass border-b border-[#e5e0db]">
        <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-3 group">
            <div className="w-9 h-9 rounded-lg gradient-purple flex items-center justify-center shadow-md group-hover:shadow-lg transition-shadow">
              <Shield className="w-4 h-4 text-white" />
            </div>
            <div>
              <span className="text-lg font-bold text-[#1e1b4b] tracking-tight">
                VibeGuard
              </span>
              <span className="text-xs text-[#7c3aed] font-semibold ml-1">
                AI
              </span>
            </div>
          </Link>

          <div className="flex items-center gap-4">
            {scanResult && (
              <button
                onClick={resetScan}
                className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium text-[#7c3aed] hover:bg-[#ede9fe] transition-colors"
              >
                <Upload className="w-4 h-4" />
                New Scan
              </button>
            )}
            <Link
              href="/"
              className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium text-[#6b7280] hover:text-[#1e1b4b] hover:bg-[#f5f0eb] transition-colors"
            >
              <ArrowLeft className="w-4 h-4" />
              Home
            </Link>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <AnimatePresence mode="wait">
          {!scanResult ? (
            /* Upload View */
            <motion.div
              key="upload"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="flex flex-col items-center justify-center min-h-[70vh]"
            >
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.1 }}
                className="text-center mb-10"
              >
                <h1 className="text-3xl md:text-4xl font-bold text-[#1e1b4b] mb-3">
                  Infrastructure Security Scanner
                </h1>
                <p className="text-[#6b7280] text-lg">
                  Upload a Terraform file to begin security analysis
                </p>
              </motion.div>

              {/* Drop Zone */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className={`w-full max-w-xl rounded-2xl border-2 border-dashed p-12 text-center transition-all cursor-pointer ${
                  dragActive
                    ? "border-[#7c3aed] bg-[#ede9fe]"
                    : "border-[#c4b5fd] hover:border-[#7c3aed] hover:bg-[#f3f0ff]"
                } ${loading ? "pointer-events-none opacity-60" : ""}`}
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragActive(true);
                }}
                onDragLeave={() => setDragActive(false)}
                onDrop={handleDrop}
                onClick={() =>
                  document.getElementById("file-input")?.click()
                }
              >
                <input
                  id="file-input"
                  type="file"
                  accept=".tf"
                  className="hidden"
                  onChange={handleFileInput}
                />

                {loading ? (
                  <div className="flex flex-col items-center gap-4">
                    <Loader2 className="w-12 h-12 text-[#7c3aed] animate-spin" />
                    <div>
                      <p className="text-[#1e1b4b] font-semibold">
                        Analyzing {uploadedFileName}...
                      </p>
                      <p className="text-sm text-[#6b7280] mt-1">
                        Running deterministic scan → AI reasoning → Attack
                        chain correlation
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-col items-center gap-4">
                    <div className="w-16 h-16 rounded-2xl bg-[#ede9fe] flex items-center justify-center">
                      <Upload className="w-8 h-8 text-[#7c3aed]" />
                    </div>
                    <div>
                      <p className="text-[#1e1b4b] font-semibold text-lg">
                        Drop your Terraform file here
                      </p>
                      <p className="text-sm text-[#6b7280] mt-1">
                        or click to browse • .tf files only
                      </p>
                    </div>
                  </div>
                )}
              </motion.div>

              {error && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="mt-6 flex items-center gap-2 px-4 py-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm"
                >
                  <AlertTriangle className="w-4 h-4" />
                  {error}
                </motion.div>
              )}

              {/* Quick Test Files */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.4 }}
                className="mt-10 text-center"
              >
                <p className="text-sm text-[#6b7280] mb-3">
                  Try with sample test files from the{" "}
                  <code className="px-2 py-0.5 rounded bg-[#ede9fe] text-[#7c3aed] text-xs font-mono">
                    /Test
                  </code>{" "}
                  folder
                </p>
                <div className="flex flex-wrap justify-center gap-2">
                  {[
                    "critical_combo.tf",
                    "public_ssh.tf",
                    "public_s3.tf",
                    "wildcard_iam.tf",
                    "vulnerable.tf",
                  ].map((name) => (
                    <span
                      key={name}
                      className="px-3 py-1.5 rounded-lg bg-white border border-[#e5e0db] text-xs font-mono text-[#6b7280]"
                    >
                      {name}
                    </span>
                  ))}
                </div>
              </motion.div>
            </motion.div>
          ) : (
            /* Dashboard Results View */
            <motion.div
              key="results"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
            >
              <DashboardView data={scanResult} />
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}
