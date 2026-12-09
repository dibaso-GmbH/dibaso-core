// Framework UI label catalogs for component tests.
import en from '../../../../libs/dibaso_common/src/dibaso_common/ui_messages/en.json';
import de from '../../../../libs/dibaso_common/src/dibaso_common/ui_messages/de.json';

export const catalog = (lang: 'en' | 'de'): Record<string, string> => ({ en, de })[lang];
