const dbx = require('../models/database');
const { hashPassword } = require('../utils');

module.exports = async (db, req, res, next, paymentProvider) => {
  try {
    const { usr, eml, pwd, c_id, payment_method_token } = req.body;
    const paymentMethodToken = payment_method_token;
    if (!usr || !eml || !c_id || !paymentMethodToken) return res.status(400).send('Bad Request');
    if (typeof eml !== 'string' || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(eml)) return res.status(400).send('Bad Request');
    if (!Number.isInteger(Number(c_id)) || Number(c_id) < 1) return res.status(400).send('Bad Request');

    const course = await dbx.get(db, 'SELECT * FROM courses WHERE id=? AND active=1', [c_id]);
    if (!course) return res.status(404).send('Curso não encontrado');

    let user = await dbx.get(db, 'SELECT id FROM users WHERE email=?', [eml]);

    await dbx.run(db, 'BEGIN');
    if (!user) {
      const hash = await hashPassword(pwd || '123456');
      const created = await dbx.run(db, 'INSERT INTO users (name,email,pass) VALUES (?,?,?)', [usr, eml, hash]);
      user = { id: created.lastID };
    }

    const authorization = await paymentProvider.authorize({
      paymentMethodToken,
      amount: course.price,
    });

    if (!authorization || authorization.status !== 'PAID') {
      await dbx.run(db, 'ROLLBACK');
      return res.status(400).send('Pagamento recusado');
    }

    const enrollment = await dbx.run(db, 'INSERT INTO enrollments (user_id,course_id) VALUES (?,?)', [user.id, c_id]);
    await dbx.run(db, 'INSERT INTO payments (enrollment_id,amount,status) VALUES (?,?,?)', [enrollment.lastID, course.price, authorization.status]);
    await dbx.run(db, "INSERT INTO audit_logs (action,created_at) VALUES (?,datetime('now'))", [`Checkout curso ${c_id} por ${user.id}`]);
    await dbx.run(db, 'COMMIT');

    res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollment.lastID });
  } catch (err) {
    try { await dbx.run(db, 'ROLLBACK'); } catch (_) {}
    next(err);
  }
};
