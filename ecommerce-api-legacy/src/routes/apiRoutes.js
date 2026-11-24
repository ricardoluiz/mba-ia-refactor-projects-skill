const checkout = require('../controllers/checkoutController');
const reports = require('../controllers/reportController');
module.exports = (app, db) => {
  app.post('/api/checkout', (req,res,next) => checkout(db,req,res,next));
  app.get('/api/admin/financial-report', (req,res,next) => reports.financial(db,req,res,next));
  app.delete('/api/users/:id', (req,res,next) => reports.removeUser(db,req,res,next));
};
