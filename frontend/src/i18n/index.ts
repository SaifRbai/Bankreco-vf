import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import fr from './locales/fr.json'
import en from './locales/en.json'
import ar from './locales/ar.json'

const STORAGE_KEY = 'bankreco_lang'
const initLng = localStorage.getItem(STORAGE_KEY) ?? 'fr'

// Set initial document direction
document.dir = initLng === 'ar' ? 'rtl' : 'ltr'

i18n
  .use(initReactI18next)
  .init({
    resources: {
      fr: { translation: fr },
      en: { translation: en },
      ar: { translation: ar },
    },
    lng: initLng,
    fallbackLng: 'fr',
    interpolation: { escapeValue: false },
  })

i18n.on('languageChanged', (lng) => {
  localStorage.setItem(STORAGE_KEY, lng)
  document.dir = lng === 'ar' ? 'rtl' : 'ltr'
})

export default i18n
