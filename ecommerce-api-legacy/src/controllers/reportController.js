const dbx = require('../models/database');
module.exports = {
 async financial(db,req,res,next) { try {
  const report=[]; const courses=await dbx.all(db,'SELECT * FROM courses',[]);
  for (const course of courses) { const students=[]; let revenue=0;
    const enrollments=await dbx.all(db,'SELECT * FROM enrollments WHERE course_id=?',[course.id]);
    for (const enrollment of enrollments) { const user=await dbx.get(db,'SELECT name,email FROM users WHERE id=?',[enrollment.user_id]); const payment=await dbx.get(db,'SELECT amount,status FROM payments WHERE enrollment_id=?',[enrollment.id]); if(payment&&payment.status==='PAID') revenue+=payment.amount; students.push({student:user?user.name:'Unknown',paid:payment?payment.amount:0}); }
    report.push({course:course.title,revenue,students}); }
  res.json(report);
 } catch(err){next(err);} },
 async removeUser(db,req,res,next) { try {
  await dbx.run(db,'BEGIN');
  await dbx.run(db,'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id=?)',[req.params.id]);
  await dbx.run(db,'DELETE FROM enrollments WHERE user_id=?',[req.params.id]);
  await dbx.run(db,'DELETE FROM users WHERE id=?',[req.params.id]);
  await dbx.run(db,'COMMIT');
  res.send('Usuário deletado');
 } catch(err) { try { await dbx.run(db,'ROLLBACK'); } catch (_) {} next(err); } }
};
