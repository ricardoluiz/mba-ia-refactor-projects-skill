const crypto = require('crypto');

const config = {
    dbUser: process.env.DB_USER || '',
    dbPass: process.env.DB_PASS || '',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
    smtpUser: process.env.SMTP_USER || '',
    port: Number(process.env.PORT || 3000)
};

class ApplicationState {
    constructor() {
        this.cache = new Map();
        this.totalRevenue = 0;
    }
    set(key, value) { this.cache.set(key, value); }
}

const applicationState = new ApplicationState();

function logAndCache(key, data) {
    applicationState.set(key, data);
}

function hashPassword(password) {
    const salt = crypto.randomBytes(16);
    return new Promise((resolve, reject) => {
        crypto.scrypt(password, salt, 64, (err, derivedKey) => {
            if (err) return reject(err);
            resolve(`scrypt:${salt.toString('base64')}:${derivedKey.toString('base64')}`);
        });
    });
}

function verifyPassword(password, encoded) {
    if (!encoded || !encoded.startsWith('scrypt:')) return false;
    const [, saltBase64, keyBase64] = encoded.split(':');
    return new Promise((resolve, reject) => {
        crypto.scrypt(password, Buffer.from(saltBase64, 'base64'), 64, (err, derivedKey) => {
            if (err) return reject(err);
            resolve(crypto.timingSafeEqual(derivedKey, Buffer.from(keyBase64, 'base64')));
        });
    });
}

module.exports = { config, logAndCache, hashPassword, verifyPassword, applicationState };
