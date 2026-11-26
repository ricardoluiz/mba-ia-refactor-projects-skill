class PaymentProvider {
  async authorize({ paymentMethodToken, amount }) {
    throw new Error('Payment provider not configured');
  }
}

class MockPaymentProvider extends PaymentProvider {
  // Test-only adapter: configure explicit scenarios instead of card prefixes.
  constructor() {
    super();
  }

  async authorize({ paymentMethodToken, amount }) {
    if (!paymentMethodToken || typeof paymentMethodToken !== 'string') {
      return { status: 'DENIED', paymentId: null };
    }

    const mockResponses = {
      'pm_test_approved': { status: 'PAID', paymentId: 'pay_test_approved' },
      'pm_test_denied': { status: 'DENIED', paymentId: null },
    };
    return mockResponses[paymentMethodToken] || { status: 'DENIED', paymentId: null };
  }
}

module.exports = { PaymentProvider, MockPaymentProvider };
