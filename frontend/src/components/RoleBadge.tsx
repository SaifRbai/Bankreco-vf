import { motion } from 'framer-motion'
import { useTranslation } from 'react-i18next'

type Role = 'client' | 'client_societe' | 'advisor' | 'admin'

const styles: Record<Role, string> = {
  client:  'bg-gradient-to-r from-primary to-primary-dark text-white',
  client_societe: 'bg-gradient-to-r from-blue-700 to-indigo-800 text-white',
  advisor: 'bg-gold text-deep-blue',
  admin:   'bg-gradient-to-r from-deep-blue to-deep-blue-dark text-white',
}

export default function RoleBadge({ role }: { role: Role }) {
  const { t } = useTranslation()
  return (
    <motion.span
      whileHover={{ scale: 1.05 }}
      className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${styles[role]}`}
    >
      {t(`roles.${role}`)}
    </motion.span>
  )
}
