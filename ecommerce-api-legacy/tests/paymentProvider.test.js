const assert = require('assert');
const { MockPaymentProvider } = require('../src/services/paymentProvider');

(async () => {
  const provider = new MockPaymentProvider();
  const approved = await provider.authorize({ paymentMethodToken: 'pm_approved_customer', amount: 997 });
  const denied = await provider.authorize({ paymentMethodToken: 'pm_denied_customer', amount: 997 });

  assert.strictEqual(approved.status, 'PAID');
  assert.strictEqual(denied.status, 'DENIED');
  console.log('payment provider smoke checks passed');
})().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
