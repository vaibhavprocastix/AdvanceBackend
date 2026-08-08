import React,{ useState } from 'react';
import API from '../api';
import { Link, Navigate, useNavigate } from 'react-router-dom';

function Signup(){
    const [email,setEmail]=useState('');
    const [password,setPassword]=useState('');
    const [msg,setMsg]=useState('');
    const [isError,setIsError]=useState(false);

    const navigate = useNavigate()

    const handleSubmit = async(e)=>{
        e.preventDefault();
        setMsg('');
        setIsError(false);

        try{
            const response = await API.post('/signup',{email,password});
            setIsError(false);
            setMsg(response.data.msg);
            
            setEmail('');
            setPassword('');

            setTimeout(()=>{
                navigate('/login');
            },1500);

        }catch(error){
            setIsError(true);
            const errorMsg = error.response?.data?.error || "Something went wrong";
            setMsg(errorMsg);
        }
    };
    return (
        <div className='auth-container'>
            <h2>Create Account</h2>
            {msg && (<div style={{color:isError?'red':'green'}}>{msg}</div>)}

            <form onSubmit={handleSubmit}>
                <div>
                    <label>Email Address:</label>
                    <input type="email" value={email} onChange={(e)=>setEmail(e.target.value)} required/>
                </div>
                <div>
                    <label>Password:</label>
                    <input type="password" value={password} onChange={(e)=>setPassword(e.target.value)}/>
                </div>
                <button type="submit">Sign Up</button>
            </form>
            <p>
            Already have an account? 
            <Link to="/login">Log in here</Link>
            </p>
        </div>
    )
}

export default Signup