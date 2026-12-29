#include "codexion.h"

void	ft_log(t_coder *coder, char *message)
{
	t_sim	*sim;

	sim = coder->sim;
	pthread_mutex_lock(&sim->log_mutex);
	if (!ft_is_stopped(sim))
		printf("%ld %d %s\n", ft_now_ms() - sim->start_time,
			coder->id, message);
	pthread_mutex_unlock(&sim->log_mutex);
}
