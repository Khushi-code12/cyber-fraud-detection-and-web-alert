export const validateEmail = (email) => {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
};

export const validatePassword = (password) => {
  return password && password.length >= 6;
};

export const validateMessage = (text) => {
  return text && text.trim().length >= 3 && text.length <= 1000;
};

export const getErrorMessage = (field, value) => {
  if (!value) return `${field} is required`;
  if (field === 'Email' && !validateEmail(value)) return 'Invalid email format';
  if (field === 'Password' && !validatePassword(value)) return 'Password must be at least 6 characters';
  if (field === 'Message' && !validateMessage(value)) return 'Message must be 3-1000 characters';
  return '';
};
