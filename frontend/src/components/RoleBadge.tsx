import { motion } from 'framer-motion'

type Role = 'client' | 'advisor' | 'admin'

const styles: Record<Role, string> = {
  client: 'bg-gradient-to-r from-primary to-primary-dark text-white',
  advisor: 'bg-gold text-deep-blue',
  admin: 'bg-gradient-to-r from-deep-blue to-deep-blue-dark text-white',
}

const labels: Record<Role, string> = {
  client: 'Client',
  advisor: 'Conseiller',
  admin: 'Administrateur',
}

export default function RoleBadge({ role }: { role: Role }) {
  return (
    <motion.span
      whileHover={{ scale: 1.05 }}
      className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${styles[role]}`}
    >
      {labels[role]}
    </motion.span>
  )
}
