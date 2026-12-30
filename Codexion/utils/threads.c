/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   threads.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:30:32 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:30:34 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

void	ft_set_stop(t_sim *sim)
{
	pthread_mutex_lock(&sim->stop_mutex);
	sim->stop = 1;
	pthread_mutex_unlock(&sim->stop_mutex);
}

static void	set_start_time(t_sim *sim)
{
	long	i;

	sim->start_time = ft_now_ms();
	i = 0;
	while (i < sim->params.number_of_coders)
	{
		sim->coders[i].last_compile_start = sim->start_time;
		i++;
	}
}

int	ft_start_threads(t_sim *sim)
{
	t_coder	*coder;

	set_start_time(sim);
	while (sim->threads_ready < sim->params.number_of_coders)
	{
		coder = &sim->coders[sim->threads_ready];
		if (pthread_create(&coder->thread, NULL, ft_coder_routine, coder) != 0)
		{
			ft_set_stop(sim);
			return (0);
		}
		sim->threads_ready++;
	}
	if (pthread_create(&sim->monitor, NULL, ft_monitor_routine, sim) != 0)
	{
		ft_set_stop(sim);
		return (0);
	}
	sim->monitor_ready = 1;
	return (1);
}

void	ft_join_threads(t_sim *sim)
{
	if (sim->monitor_ready)
		pthread_join(sim->monitor, NULL);
	sim->monitor_ready = 0;
	while (sim->threads_ready > 0)
	{
		sim->threads_ready--;
		pthread_join(sim->coders[sim->threads_ready].thread, NULL);
	}
}
