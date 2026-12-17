import { ref } from 'vue'

// État partagé du tiroir de navigation mobile pour toutes les vues
const mobileSidebarOpen = ref(false)

export function useLayout() {
	const toggleMobileSidebar = () => {
		mobileSidebarOpen.value = !mobileSidebarOpen.value
	}

	const closeMobileSidebar = () => {
		mobileSidebarOpen.value = false
	}

	return {
		mobileSidebarOpen,
		toggleMobileSidebar,
		closeMobileSidebar,
	}
}
