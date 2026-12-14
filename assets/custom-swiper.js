
function initCustomSwiper(container) {

  const sliders = container.querySelectorAll(
    '.mySwiper'
  );

  sliders.forEach(function(slider) {

    // Prevent duplicate initialization
    if (slider.swiper) return;

    // const section = slider.closest(
    //   '.custom-swiper-section'
    // );

    // const nextButton = section.querySelector(
    //   '.swiper-button-next'
    // );

    // const prevButton = section.querySelector(
    //   '.swiper-button-prev'
    // );

    // const pagination = section.querySelector(
    //   '.swiper-pagination'
    // );

    new Swiper(slider, {

        slidesPerView: 1,
        spaceBetween: 2,

        loop: true,
        direction: 'vertical',
        autoHeight: true,

        autoplay: {
            delay: 2500,
            disableOnInteraction: false,
        },

    });

  });

}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
  initCustomSwiper(document);
});

// Initialize when Shopify editor adds a section
document.addEventListener('shopify:section:load', function(event) {
  initCustomSwiper(event.target);
});

// Destroy when Shopify editor removes a section
document.addEventListener('shopify:section:unload', function(event) {
  event.target.querySelectorAll('.mySwiper').forEach(function(slider) {
    if (slider.swiper) {
      slider.swiper.destroy(true, true);
    }
  });
});
