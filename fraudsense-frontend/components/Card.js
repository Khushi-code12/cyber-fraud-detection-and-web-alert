'use client';

export default function Card({ children, className = '', ...props }) {
  return (
    <div
      className={`card ${className}`}
      style={{
        marginTop: 20,
        padding: 16,
        borderRadius: 10,
        background: 'linear-gradient(135deg, rgba(26,26,46,0.5) 0%, rgba(15,15,26,0.8) 100%)',
        border: '1px solid var(--border)',
        boxShadow: '0 4px 12px rgba(0,0,0,0.2), inset 0 1px 1px rgba(255,255,255,0.05)',
        transition: 'all 0.3s ease',
        ...props.style,
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.transform = 'translateY(-2px)';
        e.currentTarget.style.boxShadow = '0 6px 20px rgba(255,107,53,0.2), inset 0 1px 1px rgba(255,255,255,0.05)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.transform = 'translateY(0)';
        e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.2), inset 0 1px 1px rgba(255,255,255,0.05)';
      }}
      {...props}
    >
      {children}
    </div>
  );
}
