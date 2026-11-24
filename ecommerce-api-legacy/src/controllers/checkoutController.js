const crypto = require('crypto');
const dbx = require('../models/database');
module.exports = async (db, req, res, next) => {
  try {
    const { usr, eml, pwd, c_id, card } = req.body;
    if (!usr || !eml || !c_id || !card) return res.status(400).send('Bad Request');
    const course = await dbx.get(db,'SELECT * FROM courses WHERE id=? AND active=1',[c_id]);
    if (!course) return res.status(404).send('Curso não encontrado');
    let user = await dbx.get(db,'SELECT id FROM users WHERE email=?',[eml]);
    if (!user) {
      const hash = crypto.createHash('sha256').update(pwd || '123456').digest('hex');
      const created = await dbx.run(db,'INSERT INTO users (name,email,pass) VALUES (?,?,?)',[usr,eml,hash]);
      user = { id: created.lastID };
    }
    if (!card.startsWith('4')) return res.status(400).send('Pagamento recusado');
    await dbx.run(db,'BEGIN');
    const enrollment = await dbx.run(db,'INSERT INTO enrollments (user_id,course_id) VALUES (?,?)',[user.id,c_id]);
    await dbx.run(db,'INSERT INTO payments (enrollment_id,amount,status) VALUES (?,?,?)',[enrollment.lastID,course.price,'PAID']);
    await dbx.run(db,"INSERT INTO audit_logs (action,created_at) VALUES (?,datetime('now'))",[`Checkout curso ${c_id} por ${user.id}`]);
    await dbx.run(db,'COMMIT');
    res.status(200).json({msg:'Sucesso',enrollment_id:enrollment.lastID});
  } catch (err) { try { await dbx.run(db,'ROLLBACK'); } catch (_) {} next(err); }
};
