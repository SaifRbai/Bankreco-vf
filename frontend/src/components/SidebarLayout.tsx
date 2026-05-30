import { useEffect, useRef, useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Home, User, FileText, LogOut, BarChart2, Users, Package,
  Shield, Briefcase, Menu, X, Moon, Sun, Star, Bell, Search,
  CheckCheck, UserPlus, AlertCircle, Sparkles,
} from 'lucide-react'
import { useAuthStore } from '../store/authStore'
import { useThemeStore } from '../store/themeStore'
import RoleBadge from './RoleBadge'

type Role = 'client' | 'advisor' | 'admin'

const navLinks: Record<Role, { to: string; icon: typeof Home; label: string }[]> = {
  client: [
    { to: '/client/dashboard', icon: Home, label: 'Tableau de bord' },
    { to: '/client/questionnaire', icon: FileText, label: 'Questionnaire' },
    { to: '/client/profile', icon: User, label: 'Mon profil' },
    { to: '/client/dashboard#recommendations', icon: Star, label: 'Mes recommandations' },
  ],
  advisor: [
    { to: '/advisor/portfolio', icon: Briefcase, label: 'Mon portefeuille' },
  ],
  admin: [
    { to: '/admin/dashboard', icon: BarChart2, label: 'Statistiques' },
    { to: '/admin/users', icon: Users, label: 'Utilisateurs' },
    { to: '/admin/products', icon: Package, label: 'Produits' },
    { to: '/admin/audit-logs', icon: Shield, label: "Journal d'audit" },
  ],
}

const roleLabels: Record<Role, string> = {
  client: 'Espace Client',
  advisor: 'Espace Conseiller',
  admin: 'Administration',
}

interface NotifItem {
  id: number
  icon: typeof Bell
  title: string
  detail: string
  time: string
  read: boolean
}

const sampleNotifs: Record<Role, NotifItem[]> = {
  admin: [
    { id: 1, icon: UserPlus,    title: 'Nouveau client',      detail: 'amine.khalfaoui@bhbank.tn s’est inscrit',     time: 'il y a 5 min', read: false },
    { id: 2, icon: AlertCircle, title: 'Tentative de login',  detail: '3 échecs consécutifs sur karim.trabelsi',  time: 'il y a 1 h',   read: false },
    { id: 3, icon: Sparkles,    title: 'Nouveau produit',     detail: 'Le produit « Crédit Auto+ » a été ajouté', time: 'hier',         read: true  },
  ],
  advisor: [
    { id: 1, icon: UserPlus,    title: 'Client assigné',      detail: 'sarra.bouzid figure dans votre portefeuille', time: 'il y a 10 min', read: false },
    { id: 2, icon: Sparkles,    title: 'Recommandation générée', detail: 'Nouvelle reco pour mehdi.gharbi',           time: 'il y a 2 h',    read: true  },
  ],
  client: [
    { id: 1, icon: Sparkles,    title: 'Vos recommandations sont prêtes', detail: '3 produits adaptés à votre profil', time: 'il y a 15 min', read: false },
  ],
}

interface Props {
  children: React.ReactNode
}

export default function SidebarLayout({ children }: Props) {
  const { user, logout } = useAuthStore()
  const { isDark, toggle } = useThemeStore()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [notifsOpen, setNotifsOpen] = useState(false)
  const [notifs, setNotifs] = useState<NotifItem[]>(() => sampleNotifs[user?.role ?? 'client'] ?? [])
  const notifRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    if (!notifsOpen) return
    const handler = (e: MouseEvent) => {
      if (notifRef.current && !notifRef.current.contains(e.target as Node)) {
        setNotifsOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [notifsOpen])

  if (!user) return null
  const links = navLinks[user.role] || []
  const initials = user.username.slice(0, 2).toUpperCase()
  const unreadCount = notifs.filter(n => !n.read).length

  const markAllRead = () => setNotifs(prev => prev.map(n => ({ ...n, read: true })))

  function handleLogout() {
    logout()
    navigate('/login')
  }

  const SidebarContent = () => (
    <div className="flex flex-col h-full relative">
      {/* Decorative gradient blobs */}
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        <div className="absolute -top-20 -left-20 w-72 h-72 rounded-full opacity-20"
             style={{ background: 'radial-gradient(circle, #C8102E 0%, transparent 70%)' }} />
        <div className="absolute bottom-0 -right-10 w-64 h-64 rounded-full opacity-10"
             style={{ background: 'radial-gradient(circle, #C9A24B 0%, transparent 70%)' }} />
      </div>

      {/* Logo header */}
      <div className="relative px-6 pt-7 pb-6 border-b border-white/10">
        <div className="flex items-center gap-3">
          <div className="relative w-11 h-11 rounded-xl bg-white shadow-glow-red flex items-center justify-center overflow-hidden">
            <img src="/logo.png" alt="BH BANK" className="w-9 h-9 object-contain" />
          </div>
          <div>
            <p className="text-white font-display font-extrabold text-lg leading-none tracking-tight">
              BH <span className="text-primary-300">BANK</span>
            </p>
            <p className="text-white/50 text-[10px] uppercase tracking-[0.18em] mt-1">
              {roleLabels[user.role]}
            </p>
          </div>
        </div>
      </div>

      {/* User card */}
      <div className="relative px-4 pt-4 pb-5">
        <div className="flex items-center gap-3 p-3 rounded-2xl bg-white/5 border border-white/10 backdrop-blur-sm">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-primary-dark flex items-center justify-center text-white font-bold text-sm flex-shrink-0 shadow-[0_4px_12px_rgba(200,16,46,0.4)]">
            {initials}
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-white font-semibold text-sm truncate">{user.username}</p>
            <div className="mt-0.5">
              <RoleBadge role={user.role} />
            </div>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="relative flex-1 px-3 py-2 space-y-1 overflow-y-auto">
        <p className="px-4 mb-2 text-[10px] uppercase tracking-[0.18em] text-white/35 font-semibold">
          Navigation
        </p>
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) => isActive ? 'sidebar-link-active' : 'sidebar-link'}
            onClick={() => setMobileOpen(false)}
            end={to === '/client/dashboard'}
          >
            <Icon size={18} className="flex-shrink-0" />
            <span className="truncate">{label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Bottom actions */}
      <div className="relative px-3 pb-5 pt-4 space-y-1 border-t border-white/10">
        <button
          onClick={toggle}
          className="sidebar-link w-full"
          aria-label="Basculer le thème"
        >
          {isDark ? <Sun size={18} /> : <Moon size={18} />}
          <span>{isDark ? 'Mode clair' : 'Mode sombre'}</span>
        </button>
        <button
          onClick={handleLogout}
          className="sidebar-link w-full text-red-200/80 hover:text-red-100 hover:bg-red-500/10"
        >
          <LogOut size={18} />
          <span>Déconnexion</span>
        </button>

        {/* Footer signature */}
        <div className="px-4 pt-4 mt-3 border-t border-white/5">
          <p className="text-[10px] text-white/30 leading-tight">
            © {new Date().getFullYear()} BH BANK<br />
            <span className="text-white/20">Tous droits réservés</span>
          </p>
        </div>
      </div>
    </div>
  )

  return (
    <div className="flex min-h-screen bg-surface dark:bg-elegant-black">
      {/* Desktop sidebar */}
      <aside className="hidden lg:flex w-64 flex-col bg-gradient-deep flex-shrink-0 fixed h-full z-30 shadow-[10px_0_40px_-15px_rgba(11,23,38,0.35)]">
        <SidebarContent />
      </aside>

      {/* Mobile sidebar */}
      <AnimatePresence>
        {mobileOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileOpen(false)}
              className="fixed inset-0 bg-black/60 backdrop-blur-sm z-40 lg:hidden"
            />
            <motion.aside
              initial={{ x: -280 }}
              animate={{ x: 0 }}
              exit={{ x: -280 }}
              transition={{ type: 'tween', ease: [0.22, 1, 0.36, 1], duration: 0.35 }}
              className="fixed left-0 top-0 h-full w-64 bg-gradient-deep z-50 lg:hidden shadow-2xl"
            >
              <button
                onClick={() => setMobileOpen(false)}
                className="absolute top-4 right-4 z-10 w-8 h-8 rounded-lg bg-white/10 text-white/80 hover:bg-white/20 hover:text-white flex items-center justify-center transition-colors"
                aria-label="Fermer le menu"
              >
                <X size={18} />
              </button>
              <SidebarContent />
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      {/* Main content */}
      <div className="flex-1 lg:ml-64 flex flex-col min-h-screen">
        {/* Top bar */}
        <header className="sticky top-0 z-20 bg-white/80 backdrop-blur-xl border-b border-slate-200/70 px-4 lg:px-8 py-3.5 flex items-center gap-4">
          <button
            onClick={() => setMobileOpen(true)}
            className="lg:hidden w-10 h-10 rounded-xl bg-white border border-slate-200 text-deep-blue flex items-center justify-center hover:bg-deep-blue hover:text-white hover:border-deep-blue transition-colors"
            aria-label="Ouvrir le menu"
          >
            <Menu size={20} />
          </button>

          {/* Search (desktop) */}
          <div className="hidden md:flex flex-1 max-w-md relative">
            <Search size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" />
            <input
              type="search"
              placeholder="Rechercher…"
              className="w-full bg-slate-50 border border-slate-200 rounded-xl pl-10 pr-4 py-2 text-sm text-elegant-black placeholder:text-slate-400 focus:outline-none focus:border-primary focus:ring-4 focus:ring-primary/10 focus:bg-white transition-all"
            />
          </div>
          <div className="md:hidden flex-1" />

          <div className="flex items-center gap-2">
            <div ref={notifRef} className="relative">
              <button
                onClick={() => setNotifsOpen(o => !o)}
                className="relative w-10 h-10 rounded-xl bg-white border border-slate-200 text-slate-500 hover:text-deep-blue hover:border-deep-blue/40 flex items-center justify-center transition-colors"
                aria-label="Notifications"
                aria-expanded={notifsOpen}
              >
                <Bell size={18} />
                {unreadCount > 0 && (
                  <span className="absolute top-1.5 right-1.5 min-w-[16px] h-4 px-1 rounded-full bg-primary text-white text-[10px] font-bold leading-none ring-2 ring-white flex items-center justify-center animate-pulse-glow">
                    {unreadCount}
                  </span>
                )}
              </button>

              <AnimatePresence>
                {notifsOpen && (
                  <motion.div
                    initial={{ opacity: 0, y: -6, scale: 0.98 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: -6, scale: 0.98 }}
                    transition={{ duration: 0.15 }}
                    className="absolute right-0 mt-2 w-80 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden z-50"
                  >
                    <div className="flex items-center justify-between px-4 py-3 border-b border-slate-100">
                      <div>
                        <p className="text-sm font-semibold text-elegant-black">Notifications</p>
                        <p className="text-[11px] text-slate-500">
                          {unreadCount > 0 ? `${unreadCount} non lue${unreadCount > 1 ? 's' : ''}` : 'Tout est à jour'}
                        </p>
                      </div>
                      {unreadCount > 0 && (
                        <button
                          onClick={markAllRead}
                          className="flex items-center gap-1 text-[11px] font-medium text-deep-blue hover:text-primary transition-colors"
                        >
                          <CheckCheck size={14} />
                          Tout marquer lu
                        </button>
                      )}
                    </div>

                    <ul className="max-h-80 overflow-y-auto">
                      {notifs.length === 0 ? (
                        <li className="px-4 py-8 text-center text-sm text-slate-400">
                          Aucune notification
                        </li>
                      ) : (
                        notifs.map(n => {
                          const Icon = n.icon
                          return (
                            <li
                              key={n.id}
                              className={`px-4 py-3 border-b border-slate-50 last:border-0 hover:bg-slate-50 transition-colors cursor-pointer ${!n.read ? 'bg-primary/[0.03]' : ''}`}
                              onClick={() =>
                                setNotifs(prev => prev.map(x => x.id === n.id ? { ...x, read: true } : x))
                              }
                            >
                              <div className="flex gap-3">
                                <div className={`w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 ${!n.read ? 'bg-primary/10 text-primary' : 'bg-slate-100 text-slate-400'}`}>
                                  <Icon size={16} />
                                </div>
                                <div className="min-w-0 flex-1">
                                  <p className="text-sm font-semibold text-elegant-black truncate">{n.title}</p>
                                  <p className="text-xs text-slate-500 mt-0.5 line-clamp-2">{n.detail}</p>
                                  <p className="text-[10px] text-slate-400 mt-1">{n.time}</p>
                                </div>
                                {!n.read && <span className="w-2 h-2 rounded-full bg-primary mt-1.5 flex-shrink-0" />}
                              </div>
                            </li>
                          )
                        })
                      )}
                    </ul>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            <div className="hidden sm:flex items-center gap-3 pl-2 pr-3 py-1.5 rounded-xl border border-slate-200 bg-white">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-deep-blue to-deep-blue-dark flex items-center justify-center text-white font-bold text-xs">
                {initials}
              </div>
              <div className="leading-tight">
                <p className="text-xs font-semibold text-elegant-black">{user.username}</p>
                <p className="text-[10px] text-slate-500 capitalize">{user.role}</p>
              </div>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 p-4 lg:p-8">
          {children}
        </main>
      </div>
    </div>
  )
}
