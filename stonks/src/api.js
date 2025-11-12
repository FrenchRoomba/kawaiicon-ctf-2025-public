import { Router } from 'express';
import { db } from './db.js';
import { createHash } from 'node:crypto';
import { body, param, validationResult } from 'express-validator'


// Helpers

function hash_password(password) {
    const hash = createHash("sha256");
    hash.update(password)
    return hash.digest('hex');
}

function validate(...validators) {
    function ensureValid(req, res, next) {
        const result = validationResult(req);

        if(result.isEmpty()) {
            next();
        } else {
            return res.status(400)
                .json({
                    message: "Input validation failed",
                    errors: result.array()
                })
        }
    }
    return [
        ...validators,
        ensureValid
    ]
}

function require_login(req, res, next) {
    if(req.session.user_id) {
        next()
    } else {
        return res.status(401).json({
            message: `Not signed in`
        })
    }
}

// Routers

export const api = Router();
const api_auth = Router();
const api_stock = Router();


api_auth.get("/me", require_login, (req, res) => {
    const user = db.prepare("SELECT user_id, username, balance FROM users WHERE user_id = ?")
        .get(req.session.user_id);   

    return res.status(200).json({
        message: `Signed in as ${user.username}`,
        user
    })
})

api_auth.post("/signup", validate(
        body("username").notEmpty(),
        body("password").notEmpty(),
    ), (req, res) => {
    const { username, password } = req.body;
    const passwordHash = hash_password(password);

    db.prepare("INSERT INTO users (username, password) VALUES (?, ?)")
        .run(username, passwordHash);

    return res.status(200).json({
        message: `Created user ${username}`
    })
})

api_auth.post("/signin", validate(
        body("username").notEmpty(),
        body("password").notEmpty(),
    ), (req, res) => {
    const { username, password } = req.body;
    const passwordHash = hash_password(password);

    const user = db.prepare("SELECT user_id, username FROM users WHERE username = ? AND password = ? LIMIT 1")
        .get(username, passwordHash);

    if(!user) {
        return res.status(400).json({
            message: "Invalid username and/or password"
        })
    }

    req.session.username = user.username;
    req.session.user_id = user.user_id;

    return res.status(200).json({
        message: `Signed in as ${user.username}`
    })
})

// Stonks
api_stock.get("/", (req, res) => {
    const stocks = db.prepare("SELECT stock, SUM(amount) as total FROM shares GROUP BY stock").all();

    return res.status(200).json({
        stocks
    })
})

api_stock.post("/:ticker", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
    body("total_shares").isInt({ gt: 0})
), (req, res) => {
    const { ticker } = req.params;
    const { total_shares } = req.body;

    const existing_stock = db.prepare("SELECT * FROM shares WHERE stock = ? LIMIT 1").get(ticker);
    if(existing_stock)
        return res.status(400).json({
            message: `Stock ticker ${ticker} is already in use`
        })

    db.prepare("INSERT INTO shares (owner_id, stock, amount) VALUES (?, ?, ?)")
        .run(
            req.session.user_id,
            ticker,
            total_shares
        )

    return res.status(200).json({
        message: `Created stock with ticker ${ticker}`
    })
})

api_stock.get("/:ticker", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
), (req, res) => {
    const { ticker } = req.params;

    const shares = db
        .prepare(`SELECT users.username, amount FROM shares
            INNER JOIN users ON users.user_id = shares.owner_id
            WHERE stock = ?`)
        .all(ticker);

    const orders = db
        .prepare(`SELECT order_id, users.username as seller, stock_amount, price
            FROM orders
            INNER JOIN users ON users.user_id = orders.seller_id
            WHERE stock = ?`)
        .all(ticker)

    const total_shares = shares.reduce((a,s) => s.amount + a, 0);
    const ownership = shares.map(s => ({
        ...s,
        ownership_percentage: s.amount / total_shares
    }))

    

    return res.status(200).json({
        ticker,
        total_shares,
        ownership,
        orders
    })
})

api_stock.delete("/:ticker", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
), (req, res) => {
    const { ticker } = req.params;

    const flag_transcript = `I, the server, am now the sole owner of this company. My secrets are safe here, like this one: ${process.env.FLAG || "kawaiicon{TEST}"}`;


    const total_stocks = db.prepare("SELECT SUM(amount) as total FROM shares WHERE STOCK = ?").get(ticker);
    const user_stocks = db.prepare("SELECT amount FROM shares WHERE stock = ? AND owner_id = ?")
        .get(ticker, req.session.user_id);

    if(!total_stocks) {
        return res.status(400).json({
            message: `Stock ${ticker} does not exist`
        })
    }

    if(!user_stocks) {
        return res.status(400).json({
            message: `You do not own any ${ticker}`
        })
    }

    if(total_stocks.total != user_stocks.amount) {
        return res.status(400).json({
            message: `You do not own all of ${ticker}`
        })
    }

    db.prepare(`
        UPDATE shares SET amount = 0 WHERE stock = ? AND owner_id = ?
    `).run(ticker, req.session.user_id)

    db.prepare("INSERT INTO minutes (stock, date, transcript) VALUES (?,?,?)")
        .run(ticker, (new Date()).toISOString(), flag_transcript);

    
    return res.status(200).json({
        message: `Delisted ${ticker}`
    })
})

api_stock.post("/:ticker/sell", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
    body("stock_amount").isInt({gt: 0}),
    body("price").isInt({gt: 0}),
), (req, res) => {
    const { ticker } = req.params;
    const { stock_amount, price } = req.body;

    const seller_ownership = db
        .prepare(`SELECT amount FROM shares WHERE stock = ? AND owner_id = ?`)
        .get(ticker, req.session.user_id)

    if(!seller_ownership || (seller_ownership.amount < stock_amount)) {
        return res.status(400).json({
            message: `Cannot sell ${stock_amount} ${ticker} shares. You only own ${(seller_ownership && seller_ownership.amount) || 0}!`
        })
    }

    const order = db
        .prepare(`INSERT INTO orders (seller_id, stock, stock_amount, price) VALUES (?,?,?,?)`)
        .run(req.session.user_id, ticker, stock_amount, price);

    return res.status(200).json({
        message: `Created sale order for ${ticker}`,
        order_id: order.lastInsertRowid
    })
})

api_stock.post("/:ticker/buy", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
    body("order_id").isInt(),
), (req, res) => {
    const { ticker } = req.params;
    const { order_id } = req.body;

    const order = db.prepare(`
        SELECT stock_amount, seller_id, users.username as seller_name, price
        FROM orders
        INNER JOIN users ON users.user_id = orders.seller_id
        WHERE stock = ? AND order_id = ?
    `).get(ticker, order_id)

    if(!order){
        return res.status(404).json({
            message: "Order not found"
        })
    }

    const buyer_id = req.session.user_id;
    const seller_id = order.seller_id;

    const buyer_user = db.prepare("SELECT balance FROM users WHERE user_id = ?").get(buyer_id);

    if(buyer_user.balance < order.price) {
        return res.status(400).json({
            message: "Insufficient funds"
        })
    }

    const seller_ownership = db
        .prepare(`SELECT amount FROM shares WHERE stock = ? AND owner_id = ?`)
        .get(ticker, seller_id)

    const buyer_ownership = db
        .prepare(`SELECT amount FROM shares WHERE stock = ? AND owner_id = ?`)
        .get(ticker, buyer_id)

    let buyer_owned_stock = 0;
    if(buyer_ownership) {
        buyer_owned_stock += buyer_ownership.amount;
    }

    
    if(!seller_ownership || (seller_ownership.amount < order.stock_amount)) {
        db.prepare("DELETE FROM orders WHERE order_id = ? LIMIT 1").run(order_id)

        return res.status(400).json({
            message: `The offer is no longer available`
        })
    }

    try {
        db.prepare("BEGIN TRANSACTION;").run()

        db.prepare(`
            INSERT INTO shares (owner_id, stock, amount) VALUES (?, ?, ?)
            ON CONFLICT(owner_id, stock) DO
                UPDATE SET amount = (amount + ?);
            `)
            .run(buyer_id, ticker, order.stock_amount, order.stock_amount);
        
        db.prepare(`
            INSERT INTO shares (owner_id, stock, amount) VALUES (?, ?, 0)
            ON CONFLICT(owner_id, stock) DO
                UPDATE SET amount = (amount - ?);
            `)
            .run(seller_id, ticker, order.stock_amount);

        db.prepare(`UPDATE users
                SET balance = (balance - ?)
                WHERE user_id = ?;`)
            .run(order.price, buyer_id)

        db.prepare(`UPDATE users
                SET balance = (balance + ?)
                WHERE user_id = ?;`)
            .run(order.price, seller_id)


        db.prepare(`DELETE FROM orders WHERE order_id = ?;`)
            .run(order_id);

        db.prepare("COMMIT;").run()
    } catch (e){
        db.prepare("ROLLBACK;").run()
        throw e;
    }



    return res.status(200).json({
        message: `Purchased ${order.stock_amount} ${ticker} shares from ${order.seller_name}`
    })
})

api_stock.post("/:ticker/split", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
    body("ratio").notEmpty().isInt({gt: 1})
), (req, res) => {
    const { ticker } = req.params;
    const { ratio } = req.body;

    const user_ownership = db
        .prepare(`SELECT amount FROM shares WHERE stock = ? AND owner_id = ?`)
        .get(ticker, req.session.user_id)

    if(!user_ownership || user_ownership.amount <= 0) {
        return res.status(401).json({
            message: "Only owners can call a stock split"
        })
    }

    db.prepare(`UPDATE shares
        SET amount = (amount * ?)
        WHERE stock = ?
    `)
        .run(ratio,  ticker)

    db.prepare(`UPDATE orders
        SET stock_amount = (stock_amount * ?)
        WHERE stock = ?
    `)
        .run(ratio,  ticker)

    return res.status(200).json({
        message: `Split ${ticker} stock`
    })
});``

api_stock.post("/:ticker/minutes", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
    body("transcript").notEmpty().isString()
), (req, res) => {
    const { ticker } = req.params;
    const { transcript } = req.body;

    const user_ownership = db
        .prepare(`SELECT amount FROM shares WHERE stock = ? AND owner_id = ?`)
        .get(ticker, req.session.user_id)

    if(!user_ownership || user_ownership.amount <= 0) {
        return res.status(401).json({
            message: "Only owners are entitled to stock minutes"
        })
    }

    db.prepare("INSERT INTO minutes (stock, date, transcript) VALUES (?,?,?)")
        .run(ticker, (new Date()).toISOString(), transcript);


    return res.status(200).json({
        message: "Saved minutes"
    })
})


api_stock.get("/:ticker/minutes", validate(
    param("ticker").notEmpty().isLength(3).isAlpha().isUppercase(),
), (req, res) => {
    const { ticker } = req.params;

    const user_ownership = db
        .prepare(`SELECT amount FROM shares WHERE stock = ? AND owner_id = ?`)
        .get(ticker, req.session.user_id)

    if(!user_ownership || user_ownership.amount <= 0) {
        return res.status(401).json({
            message: "Only owners are entitled to stock minutes"
        })
    }

    const minutes = db
        .prepare('SELECT date, transcript FROM minutes WHERE stock = ?')
        .all(ticker);

    return res.status(200).json({
        minutes
    })
})




// Attach all sub-routers & error handlers

api.use("/auth", api_auth);
api.use("/stock", require_login, api_stock);

api.use((req, res, next) => {
    res.status(404).json({
        message: "Not Found"
    })
})

api.use((err, req, res, next) => {
    console.error(err)
    res.status(500)
        .json({
            ...err,
            message: err.message
    })
})

