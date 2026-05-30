export function formatDT(amount: number): string {
  return new Intl.NumberFormat('fr-TN').format(amount) + ' DT'
}

export function translateRole(role: string): string {
  const map: Record<string, string> = {
    client: 'Client',
    advisor: 'Conseiller',
    admin: 'Administrateur',
  }
  return map[role] ?? role
}

export function translateSituationFamiliale(code: string): string {
  const map: Record<string, string> = {
    single: 'Célibataire',
    married: 'Marié(e)',
    divorced: 'Divorcé(e)',
    widowed: 'Veuf/Veuve',
  }
  return map[code] ?? code
}

export function translateSituationPro(code: string): string {
  const map: Record<string, string> = {
    employed: 'Salarié',
    self_employed: 'Indépendant',
    unemployed: 'Sans emploi',
    retired: 'Retraité',
    student: 'Étudiant',
  }
  return map[code] ?? code
}

export function translateToleranceRisque(code: string): string {
  const map: Record<string, string> = {
    low: 'Faible',
    medium: 'Moyen',
    high: 'Élevé',
  }
  return map[code] ?? code
}

export function translateProductType(type: string): string {
  const map: Record<string, string> = {
    epargne: 'Épargne',
    credit: 'Crédit',
    assurance: 'Assurance',
    investissement: 'Investissement',
    retraite: 'Retraite',
  }
  return map[type] ?? type
}

export function translateStatut(statut: string): string {
  const map: Record<string, string> = {
    pending: 'En attente',
    accepted: 'Accepté',
    rejected: 'Refusé',
  }
  return map[statut] ?? statut
}

export function formatDateFR(isoDate: string): string {
  return new Intl.DateTimeFormat('fr-TN', {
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
  if (days === 0) return "aujourd'hui"
  if (days === 1) return 'il y a 1 jour'
  if (days < 30) return `il y a ${days} jours`
  const months = Math.floor(days / 30)
  if (months === 1) return 'il y a 1 mois'
  return `il y a ${months} mois`
}

export function getInitials(username: string): string {
  const parts = username.split(/[_\s-]/).filter(Boolean)
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
  return username.slice(0, 2).toUpperCase()
}
