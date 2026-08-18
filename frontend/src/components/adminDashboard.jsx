import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import API from '../api/client';

function AdminDashboard() {
    const [userList, setUserList] = useState([]); // Store the array of users
    const [totalUsers, setTotalUsers] = useState(0); // Store total count
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const userSession = JSON.parse(localStorage.getItem('user')) || {};
    const userEmail = userSession.email || '';

    useEffect(() => {
        if (!userEmail) {
            navigate('/login');
            return;
        }

        const fetchAdminData = async () => {
            try {
                // Hits your new backend endpoint with HTTP Basic Auth
                const response = await API.get('/admin/dashboard', {
                    auth: {
                        username: userEmail,
                        password: '' 
                    }
                });
                
                // Save the backend array and count variables into local React state
                setUserList(response.data.users);
                setTotalUsers(response.data.total_users);
            } catch (err) {
                const status = err.response?.status;
                if (status === 403) {
                    setError('Access Denied: You do not have admin privileges.');
                } else {
                    setError('Authentication failed. Please log in again.');
                }
            }
        };

        fetchAdminData();
    }, [userEmail, navigate]);

    const handleLogout = () => {
        localStorage.removeItem('user');
        navigate('/login');
    };

    return (
        <div style={{ padding: '30px', maxWidth: '900px', margin: '0 auto', fontFamily: 'Arial, sans-serif' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                <h2>Admin Control Panel</h2>
                <div>
                    <span style={{ marginRight: '15px', color: '#666' }}>Logged in as: <strong>{userEmail}</strong></span>
                    <button onClick={handleLogout} style={{ backgroundColor: '#ff4d4d', color: 'white', border: 'none', padding: '8px 15px', borderRadius: '4px', cursor: 'pointer' }}>
                        Log Out
                    </button>
                </div>
            </div>

            {error ? (
                <div style={{ padding: '15px', backgroundColor: '#ffe6e6', color: '#cc0000', borderRadius: '4px' }}>
                    <h3>{error}</h3>
                    <button onClick={() => navigate('/login')} style={{ marginTop: '10px', padding: '5px 10px', cursor: 'pointer' }}>
                        Return to Login
                    </button>
                </div>
            ) : (
                <div>
                    <div style={{ padding: '15px', backgroundColor: '#e6f7ff', borderRadius: '4px', marginBottom: '20px', border: '1px solid #91d5ff' }}>
                        <strong>Total Registered Users:</strong> {totalUsers}
                    </div>

                    <h3>Registered Users Directory</h3>
                    <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '10px' }}>
                        <thead>
                            <tr style={{ backgroundColor: '#f2f2f2', textAlign: 'left' }}>
                                <th style={{ padding: '12px', borderBottom: '2px solid #ddd' }}>ID</th>
                                <th style={{ padding: '12px', borderBottom: '2px solid #ddd' }}>Email Address</th>
                                <th style={{ padding: '12px', borderBottom: '2px solid #ddd' }}>System Role</th>
                            </tr>
                        </thead>
                        <tbody>
                            {userList.length > 0 ? (
                                userList.map((user) => (
                                    <tr key={user.id} style={{ borderBottom: '1px solid #ddd' }}>
                                        <td style={{ padding: '12px' }}>{user.id}</td>
                                        <td style={{ padding: '12px' }}>{user.email}</td>
                                        <td style={{ padding: '12px' }}>
                                            <span style={{ 
                                                padding: '4px 8px', 
                                                borderRadius: '12px', 
                                                fontSize: '12px',
                                                backgroundColor: user.role === 'admin' ? '#f5222d' : '#bae7ff',
                                                color: user.role === 'admin' ? '#fff' : '#0050b3'
                                            }}>
                                                {user.role}
                                            </span>
                                        </td>
                                    </tr>
                                ))
                            ) : (
                                <tr>
                                    <td colSpan="3" style={{ padding: '12px', textAlign: 'center', color: '#999' }}>
                                        No users found in database.
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}

export default AdminDashboard;
