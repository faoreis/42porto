#include "codexion.h"

static void	compile(t_coder *coder)
{
	t_sim	*sim;

	sim = coder->sim;
	pthread_mutex_lock(&coder->state_mutex);
	coder->last_compile_start = ft_now_ms();
	pthread_mutex_unlock(&coder->state_mutex);
	ft_log(coder, "is compiling");
	ft_sleep(sim, sim->params.time_to_compile);
	pthread_mutex_lock(&coder->state_mutex);
	coder->compiles_done++;
	pthread_mutex_unlock(&coder->state_mutex);
}

void	*ft_coder_routine(void *arg)
{
	t_coder	*coder;
	t_sim	*sim;
	long	i;

	coder = arg;
	sim = coder->sim;
	i = 0;
	while (i < sim->params.number_of_compiles_required && !ft_is_stopped(sim))
	{
		compile(coder);
		ft_log(coder, "is debugging");
		ft_sleep(sim, sim->params.time_to_debug);
		ft_log(coder, "is refactoring");
		ft_sleep(sim, sim->params.time_to_refactor);
		i++;
	}
	return (NULL);
}