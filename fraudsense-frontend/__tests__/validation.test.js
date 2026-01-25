import { validateEmail, validatePassword, validateMessage } from '@/utils/validation';

describe('Validation Utils', () => {
  describe('validateEmail', () => {
    it('should validate correct emails', () => {
      expect(validateEmail('test@example.com')).toBe(true);
      expect(validateEmail('user.name@domain.co.uk')).toBe(true);
    });

    it('should reject invalid emails', () => {
      expect(validateEmail('invalid')).toBe(false);
      expect(validateEmail('test@')).toBe(false);
      expect(validateEmail('@example.com')).toBe(false);
    });
  });

  describe('validatePassword', () => {
    it('should validate passwords >= 6 chars', () => {
      expect(validatePassword('123456')).toBe(true);
      expect(validatePassword('longpassword')).toBe(true);
    });

    it('should reject short passwords', () => {
      expect(validatePassword('12345')).toBe(false);
      expect(validatePassword('')).toBe(false);
    });
  });

  describe('validateMessage', () => {
    it('should validate messages 3-1000 chars', () => {
      expect(validateMessage('abc')).toBe(true);
      expect(validateMessage('valid message here')).toBe(true);
    });

    it('should reject invalid messages', () => {
      expect(validateMessage('ab')).toBe(false);
      expect(validateMessage('')).toBe(false);
      expect(validateMessage('x'.repeat(1001))).toBe(false);
    });
  });
});
