import React,{ useState } from 'react';
import API from '../api/client';
import { Link, useNavigate } from 'react-router-dom';

function Login(){
    const navigate = useNavigate();

    const [formData, setFormData] = useState({email:'',password:'',});
    const[status, setStatus] = useState({loading:false,error:'',fieldErrors:{},success:'',});

    const handleChange=(e)=>{
        const {name,value} = e.target;
        setFormData((prev)=>({
            ...prev,
            [name]:value,
        }));
    };

    const handleSubmit = async(e)=>{
        e.preventDefault();
        setStatus({
            loading: true,
            error:'',
            fieldErrors:{},
            success: ''
        });


        try{
            const response = await API.post('/login',formData);
            
            setStatus({
                loading: false,
                error:'',
                fieldErrors:{},
                success: response.data.msg || 'Login successful',
            });

            if(response.data.user){
                localStorage.setItem('user', JSON.stringify(response.data.user));
            }

            setFormData({email:'',password:''});

            const userRole = response.data.user?.role;

            setTimeout(()=>{
                if(userRole === 'admin'){
                    navigate('/admin/dashboard');
                }else{
                    navigate('/dashboard');
                }
            },1000);
        }catch(error){
            const resData = error.response?.data;
            setStatus({
                loading: false,
                error: resData?.error || 'Invalid email or password.',
                fieldErrors: resData?.details || {},
                success: '',
            });
        }
    };
    return (
        <div className='auth-container'>
            <h2>Login</h2>
            {status.error && <div style={{ color: 'red', marginBottom: '10px' }}>{status.error}</div>}
            {status.success && <div style={{ color: 'green', marginBottom: '10px' }}>{status.success}</div>}

            <form onSubmit={handleSubmit}>
                <div>
                    <label htmlFor="login-email">Email Address:</label>
                    <input
                        id="login-email"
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
                    <label htmlFor="login-password">Password:</label>
                    <input
                        id="login-password"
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
                    {status.loading ? 'Logging in...' : 'Login'}
                </button>
            </form>

            <p>
                Don't have an account? <Link to="/signup">Sign up here</Link>
            </p>
        </div>
    );
}

export default Login;