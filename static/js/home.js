const navItems = document.querySelectorAll(".bottom-nav-item");

navItems.forEach(item => {

    item.addEventListener("click", function() {

        navItems.forEach(nav => {
            nav.classList.remove("active");
        });

        this.classList.add("active");

        const page = this.dataset.page;

        console.log("Selected page:", page);

    });

});