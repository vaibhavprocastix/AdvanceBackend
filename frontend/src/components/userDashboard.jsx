import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

function UserDashboard() {
    const navigate = useNavigate();

    const userSession = JSON.parse(localStorage.getItem('user')) || null;

    useEffect(() => {
        if (!userSession || !userSession.email) {
            navigate('/login');
        }
    }, [userSession, navigate]);

    const handleLogout = () => {
        localStorage.removeItem('user');
        navigate('/login');
    };

    if (!userSession) return null;

    return (
        <div style={{ padding: '30px', maxWidth: '800px', margin: '0 auto', fontFamily: 'Arial, sans-serif' }}>
            {/* Top Navigation Bar */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px', borderBottom: '1px solid #eee', paddingBottom: '15px' }}>
                <div>
                    <h2 style={{ margin: 0, color: '#333' }}>Member Portal</h2>
                    <small style={{ color: '#888' }}>Welcome back to your workspace</small>
                </div>
                <button 
                    onClick={handleLogout} 
                    style={{ backgroundColor: '#ff4d4d', color: 'white', border: 'none', padding: '8px 16px', borderRadius: '6px', cursor: 'pointer', fontWeight: 'bold' }}
                >
                    Log Out
                </button>
            </div>

            {/* Profile Overview Card */}
            <div style={{ backgroundColor: '#f9fbfd', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '24px', marginBottom: '24px', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' }}>
                <h3 style={{ marginTop: 0, marginBottom: '16px', color: '#1a202c' }}>Account Profile</h3>
                
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                    <div style={{ backgroundColor: '#fff', padding: '16px', borderRadius: '6px', border: '1px solid #edf2f7' }}>
                        <span style={{ fontSize: '12px', color: '#718096', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Account ID</span>
                        <p style={{ margin: '6px 0 0 0', fontSize: '18px', fontWeight: 'bold', color: '#2d3748' }}>#{userSession.id}</p>
                    </div>

                    <div style={{ backgroundColor: '#fff', padding: '16px', borderRadius: '6px', border: '1px solid #edf2f7' }}>
                        <span style={{ fontSize: '12px', color: '#718096', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Current Role</span>
                        <p style={{ margin: '6px 0 0 0' }}>
                            <span style={{ 
                                padding: '4px 10px', 
                                borderRadius: '12px', 
                                fontSize: '13px',
                                fontWeight: 'bold',
                                backgroundColor: '#e6f7ff',
                                color: '#0050b3',
                                border: '1px solid #91d5ff'
                            }}>
                                {userSession.role || 'user'}
                            </span>
                        </p>
                    </div>

                    <div style={{ backgroundColor: '#fff', padding: '16px', borderRadius: '6px', border: '1px solid #edf2f7', gridColumn: 'span 2' }}>
                        <span style={{ fontSize: '12px', color: '#718096', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Email Address</span>
                        <p style={{ margin: '6px 0 0 0', fontSize: '16px', color: '#2d3748', fontWeight: '500' }}>{userSession.email}</p>
                    </div>
                </div>
            </div>

            {/* Quick Actions & Account Status */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                <div style={{ border: '1px solid #e2e8f0', borderRadius: '8px', padding: '20px', backgroundColor: '#fff' }}>
                    <h4 style={{ margin: '0 0 10px 0', color: '#2d3748' }}>Security Status</h4>
                    <p style={{ fontSize: '14px', color: '#4a5568', margin: '0 0 12px 0' }}>Your connection is protected with session validation.</p>
                    <span style={{ display: 'inline-block', backgroundColor: '#f0fff4', color: '#276749', padding: '4px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 'bold' }}>
                        ● Active & Verified
                    </span>
                </div>

                <div style={{ border: '1px solid #e2e8f0', borderRadius: '8px', padding: '20px', backgroundColor: '#fff' }}>
                    <h4 style={{ margin: '0 0 10px 0', color: '#2d3748' }}>Workspace Access</h4>
                    <p style={{ fontSize: '14px', color: '#4a5568', margin: '0 0 12px 0' }}>Standard tier features are enabled for your profile.</p>
                    <button 
                        disabled 
                        style={{ padding: '6px 12px', fontSize: '12px', backgroundColor: '#edf2f7', border: '1px solid #cbd5e0', borderRadius: '4px', cursor: 'not-allowed', color: '#718096' }}
                    >
                        Standard Tier
                    </button>
                </div>
            </div>
        </div>
    );
}

export default UserDashboard;