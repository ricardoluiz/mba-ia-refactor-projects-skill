module.exports = (err, req, res, next) => {
  const status = err.status || 500;
  if (!err.status) console.error('Request failed');
  res.status(status).json({ error: err.publicMessage || 'Erro interno do servidor' });
};
