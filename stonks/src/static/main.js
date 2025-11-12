let selected_stock = null;

async function api_request(endpoint, method, data = null, notify=true) {
    const response = await fetch(`/api/${endpoint}`, {
        method,
        headers: {
            "Content-Type": "application/json"
        },
        body: data == null ? undefined : JSON.stringify(data)
    })

    const json = await response.json();

    if(response.status == 200) {
        if(json.message && notify){
            $.toast({
                heading: "Success",
                text: json.message,
                icon: 'success'
            })
        }
        return json;
    } else {
        if(notify){
            $.toast({
                heading: "Error",
                text: json.message,
                icon: 'error'
            })     
        }   

        throw new Error(json)
    }
}

async function sign_up() {
    const username = $("#signin-username").val();
    const password = $("#signin-password").val();

    await api_request("auth/signup", "POST", {username, password})
}

async function sign_in(){
    const username = $("#signin-username").val();
    const password = $("#signin-password").val();

    await api_request("auth/signin", "POST", {username, password})
    check_logged_in();
}

async function delist_stock() {
    await api_request(`stock/${selected_stock}`, "DELETE")
    select_stock(null)
}

async function split_stock() {
    const ratio = parseInt($("#split-ratio").val())
    await api_request(`stock/${selected_stock}/split`, "POST", {ratio})
    refresh_stock_panel();
}

async function new_stock() {
    const ticker = $("#new-stock-ticker").val();
    const total_shares = $("#new-stock-shares").val();

    await api_request(`stock/${ticker}`, "POST", {total_shares})

    refresh_stock_list();
    $("#new-stock-form").trigger("reset");

}

async function sell_stock() {
    const stock_amount = $("#sale-shares").val()
    const price = $("#sale-price").val()

    await api_request(`stock/${selected_stock}/sell`, "POST", {stock_amount, price})
    refresh_stock_panel();
}

function select_stock(stock_ticker) {
    selected_stock = stock_ticker;
    refresh_stock_list();
    refresh_stock_panel();
}

async function refresh_stock_panel() {
    if(selected_stock == null) {
        $("#panel-no-stock-selected").removeClass("hidden");
        $("#panel-stock-details").addClass("hidden");
        return;
    }
    
    $("#stock-details-ticker").text(selected_stock);

    const stock_info = await api_request(`stock/${selected_stock}`);
    $("#x").text(JSON.stringify(stock_info));

    const chart_colors = [
        "bg-red-400 hover:bg-red-500 text-white",
        "bg-green-500 hover:bg-green-600 text-white",
        "bg-blue-400 hover:bg-blue-500 text-white",
        "bg-purple-400 hover:bg-purple-500 text-white",
    ];

    $("#stock-details-ownership-chart").empty()
    $("#stock-details-ownership-list").empty()
    

    stock_info.ownership.forEach((owner, idx) => {
        const percentage = Math.floor(owner.ownership_percentage * 100);

        const color = chart_colors[idx % chart_colors.length];
        const chart_el = $(`<div class="rounded py-1 text-center"></div>`)

        const list_el = $(`<div class="flex px-2 rounded-md items-center gap-4 hover:bg-neutral-300"></div>`)
        const list_tag_el = $(`<div class="rounded h-3 w-full max-w-8"></div>`)
        const list_text_el = $(`<div></div>`)
        
        chart_el.text(`${percentage} %`)
        list_text_el.text(`${owner.username} (${percentage}%)`)

        chart_el.css("flex", owner.amount)
        
        chart_el.addClass(color)
        list_tag_el.addClass(color)

        list_el.append(list_tag_el)
        list_el.append(list_text_el)

        $("#stock-details-ownership-chart").append(chart_el)
        $("#stock-details-ownership-list").append(list_el)

    })

    $("#stock-details-orders").empty()

    stock_info.orders.forEach(order => {
        const card_el = $(`<div class="shadow-md p-4 rounded-lg"></div>`);
        const button_el = $(`<button class="flex-none bg-green-600 hover:bg-green-700
                                text-white font-bold py-2 px-4 rounded mt-2">Buy</button>`);

        const percentage = Math.floor(order.stock_amount / stock_info.total_shares * 100);
        const properties = {
            "Seller": order.seller,
            "Shares": `${order.stock_amount} (${percentage}%)`,
            "Price": `$${order.price}`
        }

        Object.entries(properties).map(([key, value]) => {
            const base_el = $(`<div></div>`);
            const key_el = $(`<span class="font-bold"></span>`)
            const val_el = $(`<span></span>`)

            key_el.text(key + ": ")
            val_el.text(value)

            base_el.append(key_el)
            base_el.append(val_el)

            card_el.append(base_el)
        })

        card_el.append(button_el);

        button_el.click(async () => {
            const {order_id} = order;
            await api_request(`stock/${selected_stock}/buy`, "POST", {order_id})
            refresh_stock_panel();
        })

        $("#stock-details-orders").append(card_el);
    })

    if(stock_info.orders.length == 0) {
        $("#stock-details-orders").append(`<div class="text-neutral-400">No available orders</div>`)
    }

    $("#stock-minutes").empty()
    try {
        const {minutes} = await api_request(`stock/${selected_stock}/minutes`, "GET", null, false);

        minutes.forEach(({date, transcript}) => {

            const date_el = $(`<span class="font-bold"></span>`);
            const text_el = $("<pre></pre>")
            
            date_el.text(date)
            text_el.text(transcript)
        })

        if(minutes.length == 0){
            $("#stock-minutes").append(`<div class="text-neutral-400">No available minutes</div>`)
        }
    } catch (e) {
        $("#stock-minutes").append(`<div class="text-neutral-400">Only owners can view minutes</div>`)
    }


    $("#panel-no-stock-selected").addClass("hidden");
    $("#panel-stock-details").removeClass("hidden");
}

async function refresh_stock_list() {
    const {stocks} = await api_request("stock", "GET");

    $("#stock-list").empty();

    stocks.forEach(({stock}) => {
        const el = $(`<li class="w-full border rounded p-2 text-center hover:bg-blue-400 hover:text-white"></li>`)
        el.text(stock);

        el.click(() => {
            if(stock == selected_stock) select_stock(null)
            else select_stock(stock);
        })


        if(stock == selected_stock) {
            el.addClass("text-white bg-blue-500")
        } else {
            el.addClass("text-blue-400")
        }


        $("#stock-list").append(el)
    })

}

async function check_logged_in() {
    try {
        await api_request("auth/me", "GET", null, false)

        $("#modal-signin").addClass("hidden")

        refresh_stock_list()
    } catch (e) {
        $("#modal-signin").removeClass("hidden")
    }
}



$(document).ready(async function() {
    check_logged_in();
    setInterval(check_logged_in, 15000)
})