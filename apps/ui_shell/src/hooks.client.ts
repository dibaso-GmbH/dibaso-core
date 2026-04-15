export const handleError = ({ error }) => {
  console.error('ui-shell error', error);
};

if (typeof window !== 'undefined' && 'serviceWorker' in navigator) {
  navigator.serviceWorker.addEventListener('message', (event) => {
    if (event.data?.type === 'dibaso.push.subscription_changed') {
      window.dispatchEvent(new CustomEvent('dibaso:push-subscription-changed'));
    }
  });
}
