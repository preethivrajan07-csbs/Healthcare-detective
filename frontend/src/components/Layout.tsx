import { Link, Outlet, useLocation } from "react-router-dom";
import { Activity, Brain, FlaskConical, Home, Moon, Shield, Sliders, Sun } from "lucide-react";
import clsx from "clsx";
import { useEffect, useState } from "react";

const NAV = [
  { to: "/", label: "Home", icon: Home },
  { to: "/assess", label: "Risk Assessment", icon: Activity },
  { to: "/what-if", label: "What-If", icon: Sliders },
  { to: "/insights", label: "Model Insights", icon: Brain },
  { to: "/explorer", label: "Data Explorer", icon: FlaskConical },
  { to: "/ethics", label: "Ethics & Privacy", icon: Shield },
];

export default function Layout() {
  const loc = useLocation();
  const [dark, setDark] = useState(() => localStorage.getItem("hd_theme") === "dark");

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("hd_theme", dark ? "dark" : "light");
  }, [dark]);

  return (
    <div className="min-h-screen flex">
      <aside className="w-64 shrink-0 border-r border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900 hidden md:flex flex-col">
        <div className="p-6 border-b border-slate-200 dark:border-slate-800">
          <h1 className="font-display text-xl font-bold text-clinical-700 dark:text-clinical-500">
            Healthcare Detective
          </h1>
          <p className="text-xs text-slate-500 mt-1">Predictive analytics</p>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          {NAV.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              className={clsx(
                "flex items-center gap-3 rounded-xl px-4 py-2.5 text-sm font-medium transition",
                loc.pathname === to
                  ? "bg-clinical-50 text-clinical-700 dark:bg-clinical-900/40 dark:text-clinical-400"
                  : "text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800"
              )}
            >
              <Icon size={18} />
              {label}
            </Link>
          ))}
        </nav>
        <div className="p-4 border-t border-slate-200 dark:border-slate-800">
          <button
            type="button"
            onClick={() => setDark(!dark)}
            className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-400"
          >
            {dark ? <Sun size={16} /> : <Moon size={16} />}
            {dark ? "Light mode" : "Dark mode"}
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto">
        <div className="md:hidden p-4 border-b dark:border-slate-800 flex justify-between items-center">
          <span className="font-display font-bold text-clinical-700">Healthcare Detective</span>
          <button type="button" onClick={() => setDark(!dark)} className="p-2">
            {dark ? <Sun size={18} /> : <Moon size={18} />}
          </button>
        </div>
        <div className="p-6 md:p-10 max-w-6xl mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
