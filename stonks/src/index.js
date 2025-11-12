import express from 'express';
import session from 'express-session';
import { randomBytes } from 'node:crypto';
import { db } from './db.js';
import { api as api_router } from './api.js';


const app = express();
const port = parseInt(process.env.PORT) || 3000;

db.seed();

app.use(express.static('static'))
app.use(express.json())
app.use(session({
    secret: randomBytes(64).toString("hex"),
    resave: true,
    saveUninitialized: true
}))
  
app.use("/api", api_router)

app.listen(port, () => {
    console.log(`Listening on :${port}`)
})