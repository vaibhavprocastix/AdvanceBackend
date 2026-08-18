import React,{ useState } from 'react';
import API from '../api/client';
import { Link, useNavigate } from 'react-router-dom';

function Signup(){
    const navigate = useNavigate()
    const [formData, setFormData] = useState({
        email:'',
        password:'',
        role:'user',
    });

    const [status, setStatus] = useState({
        loading: false,
        error: '',
        fieldErrors: {},
        success: '',
    });

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData((prev) => ({
            ...prev,
            [name]: value,
        }));
    };

const handleSubmit = async (e) => {
        e.preventDefault();
        setStatus({ loading: true, error: '', fieldErrors: {}, success: '' });

        try {
            const response = await API.post('/signup', formData);

            setStatus({
                loading: false,
                error: '',
                fieldErrors: {},
                success: response.data.message || 'Signup successful! Redirecting to login...',
            });

            setFormData({ email: '', password: '', role: 'user' });

            setTimeout(() => {
                navigate('/login');
            }, 1500);
        } catch (err) {
            const resData = err.response?.data;
            setStatus({
                loading: false,
                error: resData?.error || 'Validation failed. Please check the inputs.',
                fieldErrors: resData?.details || {},
                success: '',
            });
        }
    };

    return (
        <div className="auth-container">
            <h2>Create Account</h2>

            {status.error && <div style={{ color: 'red', marginBottom: '10px' }}>{status.error}</div>}
            {status.success && <div style={{ color: 'green', marginBottom: '10px' }}>{status.success}</div>}

            <form onSubmit={handleSubmit}>
                <div>
                    <label htmlFor="signup-email">Email Address:</label>
                    <input
                        id="signup-email"
                        type="email"
                        name="email"
                        value={formData.email}
                        onChange={handleChange}
                        disabled={status.loading}
                        required
                    />
                    {status.fieldErrors.email && (
                        <small style={{ color: 'red', display: 'block' }}>
                            {status.fieldErrors.email.join(', ')}
                        </small>
                    )}
                </div>

                <div>
                    <label htmlFor="signup-password">Password:</label>
                    <input
                        id="signup-password"
                        type="password"
                        name="password"
                        value={formData.password}
                        onChange={handleChange}
                        disabled={status.loading}
                        required
                    />
                    {status.fieldErrors.password && (
                        <small style={{ color: 'red', display: 'block' }}>
                            {status.fieldErrors.password.join(', ')}
                        </small>
                    )}
                </div>

                <button type="submit" disabled={status.loading}>
                    {status.loading ? 'Signing up...' : 'Sign Up'}
                </button>
            </form>

            <p>
                Already have an account? <Link to="/login">Log in here</Link>
            </p>
        </div>
    );
}

export default Signup;