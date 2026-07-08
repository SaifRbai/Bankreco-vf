import { useTranslation } from 'react-i18next';

export const useLocalized = () => {
  const { i18n } = useTranslation();
  const lang = i18n.language;

  const getLocalized = (field: any): string => {
    if (!field) return '';
    // If it's already a string, return it
    if (typeof field === 'string') return field;
    
    // Extract by language fallback
    const result = field[lang] || field['fr'] || field['en'] || Object.values(field)[0] || '';
    
    // If the resolved result is still an object, recursively extract or stringify
    if (result && typeof result === 'object') {
      return result[lang] || result['fr'] || result['en'] || Object.values(result)[0] || JSON.stringify(result);
    }
    
    return typeof result === 'string' ? result : JSON.stringify(result);
  };

  return { getLocalized };
};

