import i18n from '../i18n'

export function formatDT(amount: number): string {
  return new Intl.NumberFormat('fr-TN').format(amount) + ' DT'
}

export function translateRole(role: string): string {
  return i18n.t(`roles.${role}`, { defaultValue: role })
}

export function translateSituationFamiliale(code: string): string {
  return i18n.t(`family_status.${code}`, { defaultValue: code })
}

export function translateSituationPro(code: string): string {
  return i18n.t(`job_status.${code}`, { defaultValue: code })
}

export function translateToleranceRisque(code: string): string {
  return i18n.t(`risk_levels.${code}`, { defaultValue: code })
}

export function translateProductType(type: string): string {
  return i18n.t(`product_types.${type}`, { defaultValue: type })
}

export function translateStatut(statut: string): string {
  return i18n.t(`status.${statut}`, { defaultValue: statut })
}

export function formatDateFR(isoDate: string): string {
  const locale = i18n.language === 'en' ? 'en-GB' : 'fr-TN'
  return new Intl.DateTimeFormat(locale, {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: 'Africa/Tunis',
  }).format(new Date(isoDate))
}

export function formatRelativeDate(isoDate: string): string {
  const diff = Date.now() - new Date(isoDate).getTime()
  const days = Math.floor(diff / 86_400_000)
  if (days === 0) return i18n.t('relative_date.today')
  if (days === 1) return i18n.t('relative_date.yesterday')
  if (days < 30) return i18n.t('relative_date.days_ago', { count: days })
  const months = Math.floor(days / 30)
  if (months === 1) return i18n.t('relative_date.month_ago')
  return i18n.t('relative_date.months_ago', { count: months })
}

export function getInitials(username: string): string {
  const parts = username.split(/[_\s-]/).filter(Boolean)
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
  return username.slice(0, 2).toUpperCase()
}
